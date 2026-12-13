<?php

declare(strict_types=1);

namespace Slackblocks\Tests;

use PHPUnit\Framework\TestCase;
use Slackblocks as S;

final class RichTextStylesTest extends TestCase
{
    public function testPreformattedRejectsStyledEmojiOnly(): void
    {
        new S\RichTextCodeBlock(elements: [new S\RichTextEmoji('wave')]);
        $styled = new S\RichTextEmoji('wave', style: new S\RichTextStyle(underline: false));
        $this->expectException(S\ValidationError::class);
        new S\RichTextCodeBlock(elements: [$styled]);
    }

    public function testPreservesLegacyPositionsAndTypedStyles(): void
    {
        $legacy = new S\RichTextEmoji('wave', 2, new S\JsonObject(['future' => false]));
        self::assertNull($legacy->style);
        $style = new S\RichTextStyle(underline: true, unlink: false);
        $emoji = new S\RichTextEmoji('wave', 2, style: $style);
        self::assertSame($style, $emoji->style);
        self::assertEquals(['underline' => true,'unlink' => false], json_decode(json_encode($emoji, JSON_THROW_ON_ERROR), true)['style']);
        $parsed = S\RichTextEmoji::fromJson(json_encode($emoji, JSON_THROW_ON_ERROR));
        self::assertTrue($parsed->style->underline);
        self::assertFalse($parsed->style->unlink);
        $this->expectException(S\ValidationError::class);
        new S\RichTextEmoji('wave', style: new S\RichTextStyle(code: false));
    }
}
