<?php

declare(strict_types=1);

namespace Slackblocks\Tests;

use PHPUnit\Framework\TestCase;
use Slackblocks as S;

final class RichTextReferencesTest extends TestCase
{
    public function testTableCountsDisplayedFileTextOnly(): void
    {
        $table = static function (int $count): S\TableBlock {
            $file = new S\RichTextFile('F12345678', text: str_repeat('😀', $count), url: 'https://example.com');
            $cell = new S\RichTextBlock([new S\RichTextSection([$file])]);
            return new S\TableBlock([[$cell]]);
        };
        $table(10000);
        $this->expectException(S\ValidationError::class);
        $table(10001);
    }

    public function testFileContextAndStyles(): void
    {
        self::assertSame('legacy', (new S\FileBlock('legacy'))->externalId);
        foreach ([S\RichTextColor::class => ['value' => '#abc'], S\RichTextFile::class => ['file_id' => 'F12345678'], S\RichTextCanvasMessageUnfurl::class => ['root_message_ts' => '1.000000000000000001', 'root_message_channel' => 'C12345678']] as $class => $fields) {
            $type = $class === S\RichTextColor::class ? 'color' : ($class === S\RichTextFile::class ? 'file' : 'canvas_message_unfurl');
            try {
                $class::fromJson(json_encode(['type' => $type, ...$fields, 'style' => ['code' => false]], JSON_THROW_ON_ERROR));
                self::fail('Accepted unsupported code flag');
            } catch (S\ValidationError $error) {
                self::assertSame(S\ErrorCategory::TypeMismatch, $error->category);
            }
        }
        $this->expectException(S\ValidationError::class);
        S\RichTextSection::fromJson('{"type":"rich_text_section","elements":[{"type":"file","external_id":"legacy","source":"remote"}]}');
    }
}
