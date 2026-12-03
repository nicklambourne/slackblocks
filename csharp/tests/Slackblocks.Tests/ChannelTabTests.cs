using System.Collections.Generic;
using Slackblocks.Objects;
using Xunit;
namespace Slackblocks.Tests;

public sealed class ChannelTabTests
{
    [Fact]
    public void PreservesLegacyConstructorAndNamedTabField()
    {
        var legacy = new RichTextChannel("C0261C65XNY", null, new Dictionary<string, object?> { ["future"] = true });
        Assert.Null(legacy.TabId);
        Assert.NotNull(typeof(RichTextChannel).GetConstructor(new[] { typeof(string), typeof(RichTextStyle), typeof(IReadOnlyDictionary<string, object?>) }));
        Assert.Equal("code", new RichTextChannel("C0261C65XNY", tabId: "code").TabId);
    }
}
