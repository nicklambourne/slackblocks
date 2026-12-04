using Slackblocks.Blocks;
using Xunit;
namespace Slackblocks.Tests;

public class AuthProviderTests
{
    [Fact]
    public void PreservesFalseAndDistinctFallbackRoles()
    {
        var provider = new AuthProviderBlock("github", "GitHub", false, fallback: [new DividerBlock()]);
        Assert.False(provider.IsConnected);
        Assert.Single(provider.Fallback!);
        Assert.True(typeof(IAuthProviderFallback).IsAssignableFrom(typeof(TableBlock)));
        Assert.False(typeof(IAuthProviderFallback).IsAssignableFrom(typeof(RichTextBlock)));
        Assert.False(typeof(IAuthProviderFallback).IsAssignableFrom(typeof(AuthProviderBlock)));
        Assert.False(typeof(ILayoutChild).IsAssignableFrom(typeof(AuthProviderBlock)));
    }
}
