using System;
using System.Text.Json.Nodes;
using Slackblocks.Blocks;
using Slackblocks.Internal;
using Slackblocks.Objects;
using Xunit;
namespace Slackblocks.Tests;

public sealed class RichTextReferencesTests
{
    [Fact]
    public void FileContextAndUnsupportedStyles()
    {
        Assert.Equal("legacy", new FileBlock("legacy").ExternalId);
        Assert.False(new RichTextFile("F12345678", isSkillInvocation: false).IsSkillInvocation);
        Assert.Throws<ValidationException>(() => Validator.Validate("RichTextSection", JsonNode.Parse("{\"type\":\"rich_text_section\",\"elements\":[{\"type\":\"file\",\"external_id\":\"legacy\",\"source\":\"remote\"}]}")!.AsObject()));
        Assert.Throws<ValidationException>(() => Validator.Validate("FileBlock", JsonNode.Parse("{\"type\":\"file\",\"file_id\":\"F12345678\"}")!.AsObject()));
        var style = new RichTextStyle(code: false);
        Assert.Throws<ValidationException>(() => new RichTextColor("#abc", style: style));
        Assert.Throws<ValidationException>(() => new RichTextFile("F12345678", style: style));
        Assert.Throws<ValidationException>(() => new RichTextCanvasMessageUnfurl("1.000000000000000001", "C12345678", style: style));
    }
}
