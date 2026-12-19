using System;
using System.Collections.Generic;
using Slackblocks.Objects;
using Xunit;
namespace Slackblocks.Tests;

public sealed class RichTextStylesTests
{
    [Theory]
    [InlineData("type")]
    [InlineData("citation_type")]
    public void CitationSourceRejectsDiscriminatorOverrides(string key)
    {
        Assert.Throws<ArgumentException>(() =>
            new WebCitationDetails("Docs", additionalFields: new Dictionary<string, object?> { [key] = "file" }));
    }

    [Fact]
    public void PreformattedRejectsStyledEmojiOnly()
    {
        _ = new RichTextCodeBlock([new RichTextEmoji("wave")]);
        var styled = new RichTextEmoji("wave", style: new RichTextStyle(underline: false));
        Assert.Throws<ValidationException>(() => new RichTextCodeBlock([styled]));
    }

    [Fact]
    public void LegacyConstructorsAndTypedStyleRemainAvailable()
    {
        Assert.NotNull(typeof(RichTextEmoji).GetConstructor(new[] { typeof(string), typeof(int?), typeof(IReadOnlyDictionary<string, object?>) }));
        Assert.NotNull(typeof(RichTextStyle).GetConstructor(new[] { typeof(bool?), typeof(bool?), typeof(bool?), typeof(bool?), typeof(bool?), typeof(bool?), typeof(bool?) }));
        var legacy = new RichTextEmoji("wave", 2, new Dictionary<string, object?> { { "future", false } });
        Assert.Null(legacy.Style);
        var style = new RichTextStyle(underline: true, unlink: false);
        var emoji = new RichTextEmoji("wave", 2, style: style);
        Assert.Same(style, emoji.Style);
        Assert.True(emoji.Style!.Underline);
        Assert.False(emoji.ToJsonNode()["style"]!["unlink"]!.GetValue<bool>());
        var failure = Assert.Throws<ValidationException>(() => new RichTextEmoji("wave", style: new RichTextStyle(code: false)));
        Assert.Equal(ErrorCategory.TypeMismatch, failure.Category);
        Assert.EndsWith(".style.code", failure.Path);
    }
    [Fact]
    public void ExplicitFalseLinkUnderlineIsPreserved()
    {
        var link = new RichTextLink("https://example.com", style: new RichTextStyle(underline: false));
        Assert.False(link.Style!.Underline);
    }
}
