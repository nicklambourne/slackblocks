<?php

declare(strict_types=1);

require 'vendor/autoload.php';

use Slackblocks\{MessagePayload, SectionBlock};
use Slackblocks\Examples\Sending;
use Symfony\Component\Notifier\Bridge\Slack\SlackSentMessage;
use Symfony\Contracts\HttpClient\HttpClientInterface;

$message = new MessagePayload(channel: 'C0123456789', text: 'Hello', blocks: [new SectionBlock('*Hello* from PHP')]);
return static fn(string $token, ?HttpClientInterface $http = null): SlackSentMessage => Sending::symfony($message, $token, $http);
