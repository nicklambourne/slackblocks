<?php

declare(strict_types=1);

namespace Slackblocks\Examples;

use Symfony\Component\HttpClient\DecoratorTrait;
use Symfony\Contracts\HttpClient\{HttpClientInterface, ResponseInterface};

/** Guard the Slack bridge's outgoing JSON and retry only explicit 429s. */
final class RateLimitedClient implements HttpClientInterface
{
    use DecoratorTrait;

    /** @param array<string, mixed> $payload */
    public function __construct(HttpClientInterface $client, private readonly array $payload)
    {
        $this->client = $client;
    }

    /** @param array<string, mixed> $options */
    public function request(string $method, string $url, array $options = []): ResponseInterface
    {
        // Symfony filters an empty fallback. Slackblocks distinguishes it from omitted text.
        $expected = $this->payload;
        if (($expected['text'] ?? null) === '') {
            unset($expected['text']);
        }
        if ($method !== 'POST' || $url !== 'https://slack.com/api/chat.postMessage' || ($options['json'] ?? null) !== $expected) {
            throw new \LogicException('Symfony changed the Slack method or payload. Use native cURL for this message.');
        }
        $options['json'] = $this->payload;
        for ($attempt = 0; $attempt < 3; ++$attempt) {
            $response = $this->client->request($method, $url, $options);
            $status = $response->getStatusCode();
            if ($status !== 429) {
                if ($status === 200) {
                    $data = $response->toArray(false);
                    if (($data['ok'] ?? null) !== true || !is_string($data['channel'] ?? null) || !is_string($data['ts'] ?? null)) {
                        $error = is_string($data['error'] ?? null) ? $data['error'] : 'invalid response';
                        throw new \RuntimeException('Slack API error: ' . $error);
                    }
                }
                return $response;
            }
            $delay = $response->getHeaders(false)['retry-after'] ?? [];
            if ($attempt === 2 || ($delay !== ['0'] && $delay !== ['1'])) {
                throw new \RuntimeException('Slack rate limit: retry budget exhausted or Retry-After exceeds one second');
            }
            if ($delay === ['1']) {
                usleep(1_000_000);
            }
        }
        throw new \LogicException('unreachable');
    }
}
