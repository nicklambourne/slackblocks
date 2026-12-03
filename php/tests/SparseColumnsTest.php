<?php

declare(strict_types=1);

namespace Slackblocks\Tests;

use PHPUnit\Framework\TestCase;
use Slackblocks as S;

final class SparseColumnsTest extends TestCase
{
    public function testNativeAndDecodedNullSlotsSerializeDefaultObjects(): void
    {
        $settings = [null, new S\ColumnSettings(align: S\ColumnAlign::Right, isWrapped: false), null, new S\ColumnSettings(), null];
        $table = new S\TableBlock(rows: [[new S\RawText(text: 'A')]], columnSettings: $settings);
        $expected = '[{},{"align":"right","is_wrapped":false},{},{},{}]';
        self::assertSame($expected, json_encode($table->jsonSerialize()->column_settings));
        self::assertSame($settings, $table->columnSettings);
        $legacy = '{"type":"table","rows":[[{"type":"raw_text","text":"A"}]],"column_settings":[null,{"align":"right","is_wrapped":false},null,{},null]}';
        $parsed = S\TableBlock::fromJson($legacy);
        self::assertSame($expected, json_encode($parsed->jsonSerialize()->column_settings));
        self::assertNull($parsed->columnSettings[0]);
        self::assertSame($table->toJson(), S\TableBlock::fromJson($table->toJson())->toJson());
    }
}
