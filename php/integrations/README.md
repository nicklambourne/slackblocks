# Sending Slackblocks PHP payloads

These runnable examples live in a separate Composer project. The core Slackblocks package has no HTTP or framework dependencies. Symfony provides a Slack transport and Laravel provides a notification channel.

## Run the checks

From this directory:

```sh
composer install
composer test
```

The development project installs the local PHP package as a copied Composer path dependency. Its version is pinned and guarded during release preparation. The independent `php/bin/check-package.py` gate separately proves installation of the actual ZIP outside the checkout.

The suite sends Symfony and cURL requests to a loopback server with fake tokens. It exercises Laravel's real notification channel with its supported HTTP fake. It never contacts Slack. It verifies new blocks, attachments, metadata, large integers, false flags, authentication, response errors, redirects, deadlines and bounded rate limiting. The minimum PHP lock uses Laravel 12; an independent current-PHP resolution also exercises the newest compatible Laravel, and a minimum-PHP resolution exercises dependency lower bounds.

## Symfony Slack Notifier

```php
<?php

require 'vendor/autoload.php';

use Slackblocks\{MessagePayload, SectionBlock};
use Slackblocks\Examples\Sending;

$message = new MessagePayload(channel: 'C0123456789', text: 'Hello', blocks: [new SectionBlock('Hello from PHP')]);
// Call deliberately with your application's token; this performs a network request.
$receipt = Sending::symfony($message, getenv('SLACK_BOT_TOKEN'));
$timestamp = $receipt->getMessageId();
```

[Sending.php](src/Sending.php) passes the payload to Symfony's `SlackOptions` and
uses `SlackTransport` to call `chat.postMessage`. The returned `SlackSentMessage`
exposes `getMessageId()` and `getChannelId()`. If migrating from the JoliCode
example, replace the PSR-18 client with a Symfony `HttpClientInterface`. Use
native cURL if you need the complete response array.

[RateLimitedClient.php](src/RateLimitedClient.php) checks the endpoint and JSON
before sending. It restores empty fallback text and preserves omitted text.
It rejects other changes such as a filtered empty option or routing
`post_at` to a different method. The default client disables redirects and
limits each attempt to five seconds. An injected client must enforce these
limits too. Only HTTP 429 with a single `Retry-After` value of zero or one second
can trigger a retry. Two retries give a maximum budget of 17 seconds.

## Native cURL

`Sending::curl($message, $token)` posts the complete `toJson()` payload to `https://slack.com/api/chat.postMessage`. It has the same bounded 429 policy, five-second connect/total request limits, and disabled redirects. It requires `ext-curl`, but the core package does not. Override the endpoint only for controlled test servers. Both examples throw on HTTP errors, Slack `ok: false`, malformed responses and exhausted retry budgets.

## Laravel notifications

```php
<?php

use Slackblocks\SectionBlock;
use Slackblocks\Examples\LaravelTemplate;

// Return this from your Notification::toSlack() method.
$message = LaravelTemplate::message('C0123456789', 'Fallback notification text', [new SectionBlock('*Hello* from Laravel')]);
$message->unfurlLinks(false);
```

[LaravelTemplate.php](src/LaravelTemplate.php) uses Laravel's `usingBlockKitTemplate()` API. This is explicitly a **blocks-only** bridge: set channel/fallback and other Laravel notification settings separately. It does not import a complete Slackblocks message or attachments. Laravel's template decoder turns empty JSON objects into arrays; the bridge checks for that change and throws rather than silently corrupting content. Use Symfony or native cURL for empty object-shaped extensions. Laravel handles delivery/error behavior; this bridge adds no retries to its notification channel.

Adapt these example files into your application rather than treating `Slackblocks\Examples` as part of the published core API.
