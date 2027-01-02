defmodule Slackblocks.Test.ValidConstructions do
  @moduledoc false
  alias Slackblocks.{Blocks, Elements, Objects, RichText, Views}
  # Explicit native attempts, maintained independently of the fixture JSON and API generator.
  def all do
    [
      {"blocks/alert_plain_text_limit",
       fn ->
         Blocks.Alert.new!(
           text: Objects.PlainText.new!(text: String.duplicate("😀", 200)),
           level: :info,
           block_id: String.duplicate("a", 255)
         )
       end},
      {"rich_text/citation_memory_full",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details: RichText.MemoryCitationDetails.new!(memory_id: "M12345678"),
           index: 2,
           from_llm: false,
           is_slack_url: false
         )
       end},
      {"rich_text/citation_memory_minimal",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details: RichText.MemoryCitationDetails.new!(memory_id: "M12345678")
         )
       end},
      {"rich_text/citation_message_full",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details:
             RichText.MessageCitationDetails.new!(
               channel: "C12345678",
               message_ts: "1701000042.010000"
             ),
           index: -1,
           from_llm: false,
           is_slack_url: true
         )
       end},
      {"rich_text/citation_message_minimal",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details:
             RichText.MessageCitationDetails.new!(
               channel: "C12345678",
               message_ts: "1701000042.010000"
             )
         )
       end},
      {"rich_text/citation_web_full",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details:
             RichText.WebCitationDetails.new!(
               display_name: "Slack",
               title: "Guide",
               snippet: "Read the guide"
             ),
           index: 1.5,
           from_llm: false,
           is_slack_url: false
         )
       end},
      {"rich_text/citation_web_minimal",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details: RichText.WebCitationDetails.new!(display_name: "Slack")
         )
       end},
      {"rich_text/citation_external_full",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details:
             RichText.ExternalCitationDetails.new!(
               app_name: "Docs",
               app_icon_url: "https://example.com/icon.png"
             ),
           index: 1,
           from_llm: false,
           is_slack_url: false
         )
       end},
      {"rich_text/citation_external_minimal",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details:
             RichText.ExternalCitationDetails.new!(
               app_name: "Docs",
               app_icon_url: "https://example.com/icon.png"
             )
         )
       end},
      {"rich_text/citation_file_full",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details: RichText.FileCitationDetails.new!(file_id: "F12345678", descriptor: "Brief"),
           index: 0,
           from_llm: false,
           is_slack_url: false
         )
       end},
      {"rich_text/citation_file_minimal",
       fn ->
         RichText.Citation.new!(
           url: "https://docs.slack.dev/",
           text: "Developer documentation",
           details: RichText.FileCitationDetails.new!(file_id: "F12345678")
         )
       end},
      {"rich_text/link_content_style",
       fn ->
         RichText.Link.new!(
           url: "https://example.com",
           style:
             RichText.Style.new!(
               underline: true,
               highlight: true,
               client_highlight: false,
               unlink: false,
               code: false
             )
         )
       end},
      {"rich_text/text_content_style",
       fn ->
         RichText.Text.new!(
           text: "Sample",
           style:
             RichText.Style.new!(
               underline: true,
               highlight: true,
               client_highlight: false,
               unlink: false,
               code: false
             )
         )
       end},
      {"blocks/task_icon",
       fn ->
         Blocks.TaskCard.new!(
           task_id: "read",
           title: "Read",
           status: :complete,
           icon: Objects.SlackIcon.new!(name: "book"),
           hide_title: false,
           sources: [Objects.UrlSource.new!(url: "https://docs.slack.dev/", text: "Docs")],
           block_id: "task"
         )
       end},
      {"blocks/plan_task_sources",
       fn ->
         Blocks.Plan.new!(
           title: "Plan",
           tasks: [
             Blocks.TaskCard.new!(
               task_id: "read",
               title: "Read",
               status: :complete,
               icon: Objects.SlackIcon.new!(name: "book"),
               hide_title: true,
               sources: [Objects.UrlSource.new!(url: "https://docs.slack.dev/", text: "Docs")]
             )
           ],
           block_id: "plan"
         )
       end},
      {"elements/select_search_true",
       fn ->
         Elements.StaticSelect.new!(
           options: [Objects.Option.new!(text: Objects.PlainText.new!(text: "A"), value: "a")],
           show_search_input: true
         )
       end},
      {"elements/select_search_false",
       fn ->
         Elements.StaticSelect.new!(
           options: [Objects.Option.new!(text: Objects.PlainText.new!(text: "A"), value: "a")],
           show_search_input: false
         )
       end},
      {"elements/button_disabled_at_limit",
       fn ->
         Elements.Button.new!(
           text: "Approve",
           disabled: true,
           disabled_reason: String.duplicate("😀", 150)
         )
       end},
      {"elements/button_disabled_reason",
       fn -> Elements.Button.new!(text: "Approve", disabled: true, disabled_reason: "Pending") end},
      {"elements/button_disabled",
       fn -> Elements.Button.new!(text: "Approve", disabled: true) end},
      {"elements/button_enabled",
       fn -> Elements.Button.new!(text: "Approve", disabled: false) end},
      {"rich_text/color_minimal", fn -> RichText.Color.new!(value: "#aBc") end},
      {"rich_text/color_full",
       fn ->
         RichText.Color.new!(
           value: "#aBc",
           style:
             RichText.Style.new!(
               bold: false,
               italic: false,
               strike: false,
               highlight: false,
               client_highlight: false,
               underline: false,
               unlink: false
             )
         )
       end},
      {"rich_text/file_minimal", fn -> RichText.File.new!(file_id: "F12345678") end},
      {"rich_text/file_full",
       fn ->
         RichText.File.new!(
           file_id: "F12345678",
           style:
             RichText.Style.new!(
               bold: false,
               italic: false,
               strike: false,
               highlight: false,
               client_highlight: false,
               underline: false,
               unlink: false
             ),
           text: "Quarterly notes",
           url: "https://example.com/file",
           is_skill_invocation: false
         )
       end},
      {"rich_text/canvas_message_unfurl_minimal",
       fn ->
         RichText.CanvasMessageUnfurl.new!(
           root_message_ts: "1797026400.123456",
           root_message_channel: "C12345678"
         )
       end},
      {"rich_text/canvas_message_unfurl_full",
       fn ->
         RichText.CanvasMessageUnfurl.new!(
           root_message_ts: "1797026400.123456",
           root_message_channel: "C12345678",
           style:
             RichText.Style.new!(
               bold: false,
               italic: false,
               strike: false,
               highlight: false,
               client_highlight: false,
               underline: false,
               unlink: false
             )
         )
       end},
      {"rich_text/references_parents",
       fn ->
         Blocks.RichText.new!(
           block_id: "references",
           elements: [
             RichText.Section.new!(
               elements: [
                 RichText.Color.new!(value: "#aBc"),
                 RichText.File.new!(file_id: "F12345678"),
                 RichText.CanvasMessageUnfurl.new!(
                   root_message_ts: "1797026400.123456",
                   root_message_channel: "C12345678"
                 )
               ]
             ),
             RichText.Quote.new!(
               elements: [
                 RichText.Color.new!(value: "#aBc"),
                 RichText.File.new!(file_id: "F12345678"),
                 RichText.CanvasMessageUnfurl.new!(
                   root_message_ts: "1797026400.123456",
                   root_message_channel: "C12345678"
                 )
               ]
             ),
             RichText.List.new!(
               style: :bullet,
               elements: [
                 RichText.Section.new!(
                   elements: [
                     RichText.Color.new!(value: "#aBc"),
                     RichText.File.new!(file_id: "F12345678"),
                     RichText.CanvasMessageUnfurl.new!(
                       root_message_ts: "1797026400.123456",
                       root_message_channel: "C12345678"
                     )
                   ]
                 )
               ]
             )
           ]
         )
       end},
      {"rich_text/date_minimal",
       fn -> RichText.Date.new!(timestamp: 0, format: "{date_short}") end},
      {"rich_text/date_full",
       fn ->
         RichText.Date.new!(
           timestamp: -1,
           format: "At {date_long_pretty} • {time_secs}",
           timezone: "Australia/Sydney",
           url: "https://example.com/event",
           fallback: "Before the epoch",
           style:
             RichText.Style.new!(
               bold: false,
               italic: false,
               strike: false,
               code: false,
               highlight: false,
               client_highlight: false,
               underline: false,
               unlink: false
             )
         )
       end},
      {"rich_text/date_parents",
       fn ->
         Blocks.RichText.new!(
           block_id: "dates",
           elements: [
             RichText.Section.new!(
               elements: [RichText.Date.new!(timestamp: 0, format: "{date_short}")]
             ),
             RichText.Quote.new!(
               elements: [RichText.Date.new!(timestamp: 0, format: "{date_short}")]
             ),
             RichText.List.new!(
               style: :bullet,
               elements: [
                 RichText.Section.new!(
                   elements: [
                     RichText.Date.new!(timestamp: 0, format: "{date_short}")
                   ]
                 )
               ]
             )
           ]
         )
       end},
      {"rich_text/rich_text_emoji_styled",
       fn ->
         RichText.Emoji.new!(
           name: "wave",
           skin_tone: 2,
           style:
             RichText.Style.new!(
               bold: true,
               italic: false,
               strike: true,
               highlight: false,
               client_highlight: true,
               underline: true,
               unlink: false
             )
         )
       end},
      {"rich_text/rich_text_emoji_style_false",
       fn ->
         RichText.Emoji.new!(
           name: "wave",
           style:
             RichText.Style.new!(
               bold: false,
               italic: false,
               strike: false,
               highlight: false,
               client_highlight: false,
               underline: false,
               unlink: false
             )
         )
       end},
      {"rich_text/rich_text_link_code_false",
       fn ->
         RichText.Link.new!(
           url: "https://example.com",
           style: RichText.Style.new!(code: false)
         )
       end},
      {"blocks/auth_provider_all_fallbacks",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: false,
           fallback: [
             Blocks.Context.new!(
               elements: [Objects.PlainText.new!(text: "Account status")],
               block_id: "context"
             ),
             Blocks.Divider.new!(block_id: "divider"),
             Blocks.Header.new!(text: Objects.PlainText.new!(text: "GitHub"), block_id: "header"),
             Blocks.Image.new!(
               image_url: "https://example.com/icon.png",
               alt_text: "GitHub icon",
               block_id: "image"
             ),
             Blocks.Section.new!(
               text: Objects.PlainText.new!(text: "Connect your account"),
               block_id: "section"
             ),
             Blocks.Table.new!(
               rows: [[Objects.RawText.new!(text: "Account")]],
               block_id: "table"
             ),
             Blocks.Video.new!(
               alt_text: "Connection guide",
               thumbnail_url: "https://example.com/thumb.png",
               title: Objects.PlainText.new!(text: "Connection guide"),
               video_url: "https://example.com/guide",
               block_id: "video"
             )
           ],
           block_id: "provider"
         )
       end},
      {"blocks/auth_provider_disconnected",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: false,
           block_id: "auth-0"
         )
       end},
      {"blocks/auth_provider_connected",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: true,
           description: Objects.PlainText.new!(text: "Connect your account"),
           icon_url: "https://example.com/icon.png",
           auth_url: "https://example.com/connect",
           disconnect_url: "https://example.com/disconnect",
           connected_identity: Objects.PlainText.new!(text: "octocat"),
           connected_context: Objects.PlainText.new!(text: "Example"),
           accessory:
             Elements.Overflow.new!(
               action_id: "provider-menu",
               options: [
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Account"),
                   value: "account"
                 ),
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Settings"),
                   value: "settings"
                 )
               ]
             ),
           fallback: [Blocks.Divider.new!(block_id: "auth-0")],
           block_id: "provider"
         )
       end},
      {"blocks/auth_provider_localhost",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: false,
           auth_url: "http://localhost:3000/connect",
           disconnect_url: "http://127.0.0.1/disconnect",
           block_id: "auth-0"
         )
       end},
      {"blocks/auth_provider_limits",
       fn ->
         Blocks.AuthProvider.new!(
           value: String.duplicate("😀", 150),
           name: Objects.PlainText.new!(text: String.duplicate("😀", 75)),
           is_connected: false,
           description: Objects.PlainText.new!(text: String.duplicate("😀", 150)),
           connected_identity: Objects.PlainText.new!(text: String.duplicate("😀", 75)),
           connected_context: Objects.PlainText.new!(text: String.duplicate("😀", 75)),
           auth_url:
             "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
           block_id: "auth-0"
         )
       end},
      {"blocks/auth_provider_five_options",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: false,
           accessory:
             Elements.Overflow.new!(
               action_id: "options",
               options: [
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Option 0"),
                   value: "opt0"
                 ),
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Option 1"),
                   value: "opt1"
                 ),
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Option 2"),
                   value: "opt2"
                 ),
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Option 3"),
                   value: "opt3"
                 ),
                 Objects.Option.new!(
                   text: Objects.PlainText.new!(text: "Option 4"),
                   value: "opt4"
                 )
               ]
             ),
           block_id: "auth-0"
         )
       end},
      {"blocks/auth_provider_large_fallback",
       fn ->
         Blocks.AuthProvider.new!(
           value: "github",
           name: Objects.PlainText.new!(text: "GitHub"),
           is_connected: false,
           fallback: [
             Blocks.Divider.new!(block_id: "auth-1"),
             Blocks.Divider.new!(block_id: "auth-2"),
             Blocks.Divider.new!(block_id: "auth-3"),
             Blocks.Divider.new!(block_id: "auth-4"),
             Blocks.Divider.new!(block_id: "auth-5"),
             Blocks.Divider.new!(block_id: "auth-6"),
             Blocks.Divider.new!(block_id: "auth-7"),
             Blocks.Divider.new!(block_id: "auth-8"),
             Blocks.Divider.new!(block_id: "auth-9"),
             Blocks.Divider.new!(block_id: "auth-10"),
             Blocks.Divider.new!(block_id: "auth-11"),
             Blocks.Divider.new!(block_id: "auth-12"),
             Blocks.Divider.new!(block_id: "auth-13"),
             Blocks.Divider.new!(block_id: "auth-14"),
             Blocks.Divider.new!(block_id: "auth-15"),
             Blocks.Divider.new!(block_id: "auth-16"),
             Blocks.Divider.new!(block_id: "auth-17"),
             Blocks.Divider.new!(block_id: "auth-18"),
             Blocks.Divider.new!(block_id: "auth-19"),
             Blocks.Divider.new!(block_id: "auth-20"),
             Blocks.Divider.new!(block_id: "auth-21"),
             Blocks.Divider.new!(block_id: "auth-22"),
             Blocks.Divider.new!(block_id: "auth-23"),
             Blocks.Divider.new!(block_id: "auth-24"),
             Blocks.Divider.new!(block_id: "auth-25"),
             Blocks.Divider.new!(block_id: "auth-26"),
             Blocks.Divider.new!(block_id: "auth-27"),
             Blocks.Divider.new!(block_id: "auth-28"),
             Blocks.Divider.new!(block_id: "auth-29"),
             Blocks.Divider.new!(block_id: "auth-30"),
             Blocks.Divider.new!(block_id: "auth-31"),
             Blocks.Divider.new!(block_id: "auth-32"),
             Blocks.Divider.new!(block_id: "auth-33"),
             Blocks.Divider.new!(block_id: "auth-34"),
             Blocks.Divider.new!(block_id: "auth-35"),
             Blocks.Divider.new!(block_id: "auth-36"),
             Blocks.Divider.new!(block_id: "auth-37"),
             Blocks.Divider.new!(block_id: "auth-38"),
             Blocks.Divider.new!(block_id: "auth-39"),
             Blocks.Divider.new!(block_id: "auth-40"),
             Blocks.Divider.new!(block_id: "auth-41"),
             Blocks.Divider.new!(block_id: "auth-42"),
             Blocks.Divider.new!(block_id: "auth-43"),
             Blocks.Divider.new!(block_id: "auth-44"),
             Blocks.Divider.new!(block_id: "auth-45"),
             Blocks.Divider.new!(block_id: "auth-46"),
             Blocks.Divider.new!(block_id: "auth-47"),
             Blocks.Divider.new!(block_id: "auth-48"),
             Blocks.Divider.new!(block_id: "auth-49"),
             Blocks.Divider.new!(block_id: "auth-50"),
             Blocks.Divider.new!(block_id: "auth-51"),
             Blocks.Divider.new!(block_id: "auth-52"),
             Blocks.Divider.new!(block_id: "auth-53"),
             Blocks.Divider.new!(block_id: "auth-54"),
             Blocks.Divider.new!(block_id: "auth-55"),
             Blocks.Divider.new!(block_id: "auth-56"),
             Blocks.Divider.new!(block_id: "auth-57"),
             Blocks.Divider.new!(block_id: "auth-58"),
             Blocks.Divider.new!(block_id: "auth-59"),
             Blocks.Divider.new!(block_id: "auth-60"),
             Blocks.Divider.new!(block_id: "auth-61"),
             Blocks.Divider.new!(block_id: "auth-62"),
             Blocks.Divider.new!(block_id: "auth-63"),
             Blocks.Divider.new!(block_id: "auth-64"),
             Blocks.Divider.new!(block_id: "auth-65"),
             Blocks.Divider.new!(block_id: "auth-66"),
             Blocks.Divider.new!(block_id: "auth-67"),
             Blocks.Divider.new!(block_id: "auth-68"),
             Blocks.Divider.new!(block_id: "auth-69"),
             Blocks.Divider.new!(block_id: "auth-70"),
             Blocks.Divider.new!(block_id: "auth-71"),
             Blocks.Divider.new!(block_id: "auth-72"),
             Blocks.Divider.new!(block_id: "auth-73"),
             Blocks.Divider.new!(block_id: "auth-74"),
             Blocks.Divider.new!(block_id: "auth-75"),
             Blocks.Divider.new!(block_id: "auth-76"),
             Blocks.Divider.new!(block_id: "auth-77"),
             Blocks.Divider.new!(block_id: "auth-78"),
             Blocks.Divider.new!(block_id: "auth-79"),
             Blocks.Divider.new!(block_id: "auth-80"),
             Blocks.Divider.new!(block_id: "auth-81"),
             Blocks.Divider.new!(block_id: "auth-82"),
             Blocks.Divider.new!(block_id: "auth-83"),
             Blocks.Divider.new!(block_id: "auth-84"),
             Blocks.Divider.new!(block_id: "auth-85"),
             Blocks.Divider.new!(block_id: "auth-86"),
             Blocks.Divider.new!(block_id: "auth-87"),
             Blocks.Divider.new!(block_id: "auth-88"),
             Blocks.Divider.new!(block_id: "auth-89"),
             Blocks.Divider.new!(block_id: "auth-90"),
             Blocks.Divider.new!(block_id: "auth-91"),
             Blocks.Divider.new!(block_id: "auth-92"),
             Blocks.Divider.new!(block_id: "auth-93"),
             Blocks.Divider.new!(block_id: "auth-94"),
             Blocks.Divider.new!(block_id: "auth-95"),
             Blocks.Divider.new!(block_id: "auth-96"),
             Blocks.Divider.new!(block_id: "auth-97"),
             Blocks.Divider.new!(block_id: "auth-98"),
             Blocks.Divider.new!(block_id: "auth-99"),
             Blocks.Divider.new!(block_id: "auth-100"),
             Blocks.Divider.new!(block_id: "auth-101")
           ],
           block_id: "auth-0"
         )
       end},
      {"views/home_auth_provider",
       fn ->
         Views.Home.new!(
           blocks: [
             Blocks.AuthProvider.new!(
               value: "github",
               name: Objects.PlainText.new!(text: "GitHub"),
               is_connected: false,
               block_id: "auth-0"
             )
           ]
         )
       end},
      {"views/modal_auth_provider",
       fn ->
         Views.Modal.new!(
           title: Objects.PlainText.new!(text: "Surface updates"),
           blocks: [
             Blocks.AuthProvider.new!(
               value: "github",
               name: Objects.PlainText.new!(text: "GitHub"),
               is_connected: false,
               block_id: "auth-0"
             )
           ]
         )
       end},
      {"rich_text/channel_code_tab",
       fn -> RichText.Channel.new!(channel_id: "C0261C65XNY", tab_id: "code") end},
      {"rich_text/channel_view_tab",
       fn -> RichText.Channel.new!(channel_id: "C0261C65XNY", tab_id: "V12345678") end},
      {"rich_text/channel_long_tab_id",
       fn ->
         RichText.Channel.new!(channel_id: "C0261C65XNY", tab_id: String.duplicate("x", 3001))
       end},
      {"views/home_surface_updates",
       fn ->
         Views.Home.new!(
           blocks: [
             Blocks.Alert.new!(
               text: Objects.PlainText.new!(text: "Home alert"),
               level: :info,
               block_id: "alert"
             ),
             Blocks.Markdown.new!(text: "**Home markdown**", block_id: "markdown"),
             Blocks.Layout.new!(
               label: "Layout",
               rows: [
                 Objects.LayoutRow.new!(
                   items: [
                     Objects.LayoutItem.new!(
                       block:
                         Blocks.Alert.new!(
                           text: Objects.PlainText.new!(text: "Home alert"),
                           level: :info,
                           block_id: "nested-alert"
                         )
                     )
                   ]
                 )
               ],
               block_id: "layout"
             )
           ]
         )
       end},
      {"views/modal_surface_updates",
       fn ->
         Views.Modal.new!(
           title: Objects.PlainText.new!(text: "Surface updates"),
           blocks: [
             Blocks.Markdown.new!(text: "**Modal markdown**", block_id: "markdown"),
             Blocks.Table.new!(rows: [[Objects.RawText.new!(text: "Cell")]], block_id: "table"),
             Blocks.Layout.new!(
               label: "Layout",
               rows: [
                 Objects.LayoutRow.new!(
                   items: [
                     Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "divider"))
                   ]
                 )
               ],
               block_id: "layout",
               fallback: [
                 Blocks.Table.new!(
                   rows: [[Objects.RawText.new!(text: "Cell")]],
                   block_id: "fallback-table"
                 )
               ]
             )
           ]
         )
       end},
      {"views/home_markdown_at_limit",
       fn ->
         Views.Home.new!(
           blocks: [
             Blocks.Markdown.new!(text: String.duplicate("😀", 6000), block_id: "first"),
             Blocks.Markdown.new!(text: String.duplicate("😀", 6000), block_id: "second")
           ]
         )
       end},
      {"views/modal_markdown_at_limit",
       fn ->
         Views.Modal.new!(
           title: Objects.PlainText.new!(text: "Surface updates"),
           blocks: [
             Blocks.Markdown.new!(text: String.duplicate("😀", 6000), block_id: "first"),
             Blocks.Markdown.new!(text: String.duplicate("😀", 6000), block_id: "second")
           ]
         )
       end},
      {"blocks/layout_chart_majority",
       fn ->
         Blocks.Layout.new!(
           label: "Chart summary",
           block_id: "layout",
           rows: [
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(
                   block:
                     Blocks.DataVisualization.new!(
                       title: "Chart",
                       block_id: "chart",
                       chart:
                         Objects.PieChart.new!(
                           segments: [Objects.ChartSegment.new!(label: "One", value: 1)]
                         )
                     ),
                   width: :wide
                 ),
                 Objects.LayoutItem.new!(
                   block: Blocks.Divider.new!(block_id: "child"),
                   width: :standard
                 )
               ]
             )
           ]
         )
       end},
      {"blocks/layout_block",
       fn ->
         Blocks.Layout.new!(
           label: "Layout",
           rows: [
             Objects.LayoutRow.new!(
               items: [Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child"))]
             )
           ],
           block_id: "layout"
         )
       end},
      {"blocks/layout_styled",
       fn ->
         Blocks.Layout.new!(
           label: "Status",
           rows: [
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(
                   block: Blocks.Divider.new!(block_id: "0"),
                   width: :narrow,
                   horizontal_alignment: :start
                 ),
                 Objects.LayoutItem.new!(
                   block: Blocks.Divider.new!(block_id: "1"),
                   width: :standard,
                   horizontal_alignment: :center
                 ),
                 Objects.LayoutItem.new!(
                   block: Blocks.Divider.new!(block_id: "2"),
                   width: :wide,
                   horizontal_alignment: :end
                 )
               ]
             )
           ],
           block_id: "layout",
           is_label_visible: true,
           grid_lines: :rows,
           fallback: [Blocks.Divider.new!(block_id: "fallback")]
         )
       end},
      {"blocks/layout_empty_fallback",
       fn ->
         Blocks.Layout.new!(
           label: "Layout",
           rows: [
             Objects.LayoutRow.new!(
               items: [Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child"))]
             )
           ],
           block_id: "layout",
           is_label_visible: false,
           grid_lines: :none,
           fallback: []
         )
       end},
      {"blocks/layout_limits",
       fn ->
         Blocks.Layout.new!(
           label: String.duplicate("😀", 150),
           rows: [
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_0_0")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_0_1")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_0_2"))
               ]
             ),
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_1_0")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_1_1")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_1_2"))
               ]
             ),
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_2_0")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_2_1")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_2_2"))
               ]
             ),
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_3_0")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_3_1")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_3_2"))
               ]
             ),
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_4_0")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_4_1")),
                 Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child_4_2"))
               ]
             )
           ],
           block_id: "layout",
           grid_lines: :outer
         )
       end},
      {"blocks/layout_container",
       fn ->
         Blocks.Layout.new!(
           label: "Layout",
           rows: [
             Objects.LayoutRow.new!(
               items: [
                 Objects.LayoutItem.new!(
                   block:
                     Blocks.Container.new!(
                       title: Objects.PlainText.new!(text: "Container"),
                       child_blocks: [Blocks.Divider.new!(block_id: "child")],
                       width: :standard,
                       is_collapsible: false,
                       default_collapsed: false,
                       has_header_divider: false,
                       block_id: "container"
                     )
                 )
               ]
             )
           ],
           block_id: "layout"
         )
       end},
      {"blocks/container_layout",
       fn ->
         Blocks.Container.new!(
           title: Objects.PlainText.new!(text: "Container"),
           child_blocks: [
             Blocks.Layout.new!(
               label: "Layout",
               rows: [
                 Objects.LayoutRow.new!(
                   items: [Objects.LayoutItem.new!(block: Blocks.Divider.new!(block_id: "child"))]
                 )
               ],
               block_id: "layout"
             )
           ],
           width: :standard,
           is_collapsible: false,
           default_collapsed: false,
           has_header_divider: false,
           block_id: "container"
         )
       end},
      {"attachments/attachment_multi_block",
       fn ->
         Slackblocks.Attachment.new!(
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "I like pretty colours"),
               block_id: "fake_block_id_0"
             ),
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "I don't like pretty colours"),
               block_id: "fake_block_id_1"
             )
           ],
           color: "#8800ff"
         )
       end},
      {"attachments/attachment_simple",
       fn ->
         Slackblocks.Attachment.new!(
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "I like pretty colours"),
               block_id: "fake_block_id"
             )
           ],
           color: "#000000",
           fallback: "Colours preference"
         )
       end},
      {"blocks/actions_block_checkboxes",
       fn ->
         Blocks.Actions.new!(
           elements: [
             Elements.Checkboxes.new!(
               action_id: "actionId-0",
               options: [
                 Objects.Option.new!(
                   text: Objects.MarkdownText.new!(text: "*a*"),
                   value: "a",
                   description: Objects.PlainText.new!(text: "*a*")
                 ),
                 Objects.Option.new!(
                   text: Objects.MarkdownText.new!(text: "*b*"),
                   value: "b",
                   description: Objects.PlainText.new!(text: "*b*")
                 ),
                 Objects.Option.new!(
                   text: Objects.MarkdownText.new!(text: "*c*"),
                   value: "c",
                   description: Objects.PlainText.new!(text: "*c*")
                 )
               ]
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/alert_block",
       fn ->
         Blocks.Alert.new!(
           text: Objects.MarkdownText.new!(text: "The work is mysterious and important."),
           level: :info,
           block_id: "fake_block_id"
         )
       end},
      {"blocks/card_block",
       fn ->
         Blocks.Card.new!(
           hero_image:
             Elements.Image.new!(
               alt_text: "Sample hero image",
               image_url: "https://picsum.photos/400/300"
             ),
           title: Objects.MarkdownText.new!(text: "Lumon Industries"),
           subtitle: Objects.MarkdownText.new!(text: "Committed to work-life balance"),
           body: Objects.MarkdownText.new!(text: "Please enjoy each card equally."),
           actions: [
             Elements.Button.new!(
               text: Objects.PlainText.new!(text: "Action Button"),
               action_id: "button_action"
             )
           ],
           slack_icon: Objects.SlackIcon.new!(name: "bot"),
           subtext: Objects.MarkdownText.new!(text: "A card assembled by slackblocks."),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/carousel_block",
       fn ->
         Blocks.Carousel.new!(
           elements: [
             Blocks.Card.new!(
               title: Objects.MarkdownText.new!(text: "First result"),
               block_id: "card_1"
             ),
             Blocks.Card.new!(
               title: Objects.MarkdownText.new!(text: "Second result"),
               block_id: "card_2"
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/container_block",
       fn ->
         Blocks.Container.new!(
           child_blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "All systems operational."),
               block_id: "child_1"
             )
           ],
           title: Objects.PlainText.new!(text: "Deployment summary"),
           subtitle: Objects.MarkdownText.new!(text: "Production is healthy"),
           width: :standard,
           is_collapsible: false,
           default_collapsed: false,
           has_header_divider: true,
           block_id: "fake_block_id"
         )
       end},
      {"blocks/context_actions_feedback_buttons",
       fn ->
         Blocks.ContextActions.new!(
           elements: [
             Elements.FeedbackButtons.new!(
               positive_button:
                 Objects.FeedbackButton.new!(
                   text: Objects.PlainText.new!(text: "Good"),
                   value: "positive_feedback",
                   accessibility_label: "Mark this response as good"
                 ),
               negative_button:
                 Objects.FeedbackButton.new!(
                   text: Objects.PlainText.new!(text: "Bad"),
                   value: "negative_feedback",
                   accessibility_label: "Mark this response as bad"
                 ),
               action_id: "feedback_buttons_1"
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/context_actions_icon_button",
       fn ->
         Blocks.ContextActions.new!(
           elements: [
             Elements.IconButton.new!(
               text: Objects.PlainText.new!(text: "Delete"),
               icon: :trash,
               action_id: "delete_button",
               value: "delete_item"
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/context_block_text_only",
       fn ->
         Blocks.Context.new!(
           elements: [Objects.MarkdownText.new!(text: "Hello, world!")],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/data_table_block",
       fn ->
         Blocks.DataTable.new!(
           rows: [
             [
               Objects.RawText.new!(text: "Name"),
               Objects.RawText.new!(text: "Score")
             ],
             [
               Objects.RawText.new!(text: "Alice"),
               Objects.RawNumber.new!(value: 42, text: "42")
             ]
           ],
           caption: "Team scores",
           page_size: 5,
           row_header_column_index: 0,
           block_id: "fake_block_id"
         )
       end},
      {"blocks/data_visualization_area",
       fn ->
         Blocks.DataVisualization.new!(
           title: "Daily Active Users",
           chart:
             Objects.AreaChart.new!(
               series: [
                 Objects.DataSeries.new!(
                   name: "Free Tier",
                   data: [
                     Objects.DataPoint.new!(label: "Mon", value: 12_000),
                     Objects.DataPoint.new!(label: "Tue", value: 13_500)
                   ]
                 )
               ],
               axis_config:
                 Objects.AxisConfig.new!(
                   categories: ["Mon", "Tue"],
                   x_label: "Day",
                   y_label: "Users"
                 )
             ),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/data_visualization_bar",
       fn ->
         Blocks.DataVisualization.new!(
           title: "Pies by Tastiness",
           chart:
             Objects.BarChart.new!(
               series: [
                 Objects.DataSeries.new!(
                   name: "Pies",
                   data: [
                     Objects.DataPoint.new!(label: "Pumpkin", value: 70),
                     Objects.DataPoint.new!(label: "Blueberry", value: 90)
                   ]
                 )
               ],
               axis_config:
                 Objects.AxisConfig.new!(
                   categories: ["Pumpkin", "Blueberry"],
                   x_label: "Pies",
                   y_label: "Tastiness"
                 )
             ),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/data_visualization_line",
       fn ->
         Blocks.DataVisualization.new!(
           title: "Weekly Paper Sales",
           chart:
             Objects.LineChart.new!(
               series: [
                 Objects.DataSeries.new!(
                   name: "Website",
                   data: [
                     Objects.DataPoint.new!(label: "Week 1", value: 32_000),
                     Objects.DataPoint.new!(label: "Week 2", value: 35_000)
                   ]
                 ),
                 Objects.DataSeries.new!(
                   name: "In-store",
                   data: [
                     Objects.DataPoint.new!(label: "Week 1", value: 28_000),
                     Objects.DataPoint.new!(label: "Week 2", value: 31_000)
                   ]
                 )
               ],
               axis_config:
                 Objects.AxisConfig.new!(
                   categories: ["Week 1", "Week 2"],
                   x_label: "Week",
                   y_label: "Paper Sales (USD)"
                 )
             ),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/data_visualization_pie",
       fn ->
         Blocks.DataVisualization.new!(
           title: "My Favorite Candy Bars",
           chart:
             Objects.PieChart.new!(
               segments: [
                 Objects.ChartSegment.new!(label: "Kit Kat", value: 45),
                 Objects.ChartSegment.new!(label: "Twix", value: 28),
                 Objects.ChartSegment.new!(label: "Crunch", value: 18),
                 Objects.ChartSegment.new!(label: "Milky Way", value: 9)
               ]
             ),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/divider_block_only", fn -> Blocks.Divider.new!(block_id: "fake_block_id") end},
      {"blocks/file_block_only",
       fn ->
         Blocks.File.new!(
           external_id: "external_id",
           source: "remote",
           block_id: "fake_block_id"
         )
       end},
      {"blocks/header_block_emoji_at_limit",
       fn ->
         Blocks.Header.new!(
           text: Objects.PlainText.new!(text: String.duplicate("😀", 150)),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/header_block_only",
       fn ->
         Blocks.Header.new!(
           text: Objects.PlainText.new!(text: "AloHa!"),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/header_block_text_at_limit",
       fn ->
         Blocks.Header.new!(
           text: Objects.PlainText.new!(text: String.duplicate("x", 150)),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/image_block_only",
       fn ->
         Blocks.Image.new!(
           image_url: "https://api.slack.com/img/blocks/bkb_template_images/beagle.png",
           alt_text: "image1",
           title: Objects.PlainText.new!(text: "image1"),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/image_block_slack_file",
       fn ->
         Blocks.Image.new!(
           slack_file:
             Objects.SlackFile.new!(
               url: "https://files.slack.com/files-pri/T0123456-F0123ABC456/kitten.png"
             ),
           alt_text: "An incredibly cute kitten.",
           block_id: "fake_block_id"
         )
       end},
      {"blocks/input_block_only",
       fn ->
         Blocks.Input.new!(
           label: Objects.PlainText.new!(text: "Label", emoji: true),
           element: Elements.PlainTextInput.new!(action_id: "action"),
           block_id: "fake_block_id",
           hint: Objects.PlainText.new!(text: "Hint", emoji: true),
           optional: true
         )
       end},
      {"blocks/markdown_block_basic",
       fn ->
         Blocks.Markdown.new!(text: "**Hello**, _world_!", block_id: "fake_block_id")
       end},
      {"blocks/markdown_empty",
       fn -> Blocks.Markdown.new!(text: "", block_id: "fake_block_id") end},
      {"blocks/plan_block",
       fn ->
         Blocks.Plan.new!(
           title: "Thinking completed",
           tasks: [
             Blocks.TaskCard.new!(
               task_id: "call_001",
               title: "Fetched user profile information",
               output:
                 Blocks.RichText.new!(
                   elements: [
                     RichText.Section.new!(
                       elements: [RichText.Text.new!(text: "Profile data loaded")]
                     )
                   ],
                   block_id: "plan_output"
                 ),
               status: :complete
             ),
             Blocks.TaskCard.new!(
               task_id: "call_002",
               title: "Checked user permissions",
               status: :pending
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/rich_text_block_basic",
       fn ->
         Blocks.RichText.new!(
           elements: [
             RichText.Section.new!(
               elements: [
                 RichText.Text.new!(
                   text: "You 'bout to witness hip-hop in its most purest",
                   style: RichText.Style.new!(bold: true)
                 ),
                 RichText.Text.new!(
                   text: "Most rawest form, flow almost flawless",
                   style: RichText.Style.new!(strike: true)
                 ),
                 RichText.Text.new!(
                   text: "Most hardest, most honest known artist",
                   style: RichText.Style.new!(italic: true)
                 )
               ]
             )
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/section_block_both_text_and_fields",
       fn ->
         Blocks.Section.new!(
           text: Objects.MarkdownText.new!(text: "Hello"),
           fields: [
             Objects.MarkdownText.new!(text: "Are you"),
             Objects.PlainText.new!(text: "There?", emoji: true)
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/section_block_empty_text_field_value",
       fn ->
         Blocks.Section.new!(
           fields: [
             Objects.MarkdownText.new!(text: "Highly"),
             Objects.PlainText.new!(text: "Strung", emoji: true)
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/section_block_fields",
       fn ->
         Blocks.Section.new!(
           text: Objects.MarkdownText.new!(text: "Test:"),
           fields: [
             Objects.PlainText.new!(text: "foo"),
             Objects.MarkdownText.new!(text: "bar")
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/section_block_single_field_value_coercion",
       fn ->
         Blocks.Section.new!(
           fields: [Objects.MarkdownText.new!(text: "Lowly")],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/section_block_text_only",
       fn ->
         Blocks.Section.new!(
           text: Objects.MarkdownText.new!(text: "Hello, world!"),
           block_id: "fake_block_id"
         )
       end},
      {"blocks/table_block",
       fn ->
         Blocks.Table.new!(
           rows: [
             [
               Objects.RawText.new!(text: "Header A"),
               Objects.RawText.new!(text: "Header B")
             ],
             [
               Objects.RawText.new!(text: "Data 1A"),
               Blocks.RichText.new!(
                 elements: [
                   RichText.Section.new!(
                     elements: [
                       RichText.Link.new!(url: "https://slack.com", text: "Data 1B")
                     ]
                   )
                 ]
               )
             ],
             [
               Objects.RawText.new!(text: "Data 2A"),
               Blocks.RichText.new!(
                 elements: [
                   RichText.Section.new!(
                     elements: [
                       RichText.Link.new!(url: "https://slack.com", text: "Data 2B")
                     ]
                   )
                 ]
               )
             ]
           ],
           column_settings: [
             Objects.ColumnSettings.new!(is_wrapped: true),
             Objects.ColumnSettings.new!(align: :right)
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/table_sparse_defaults",
       fn ->
         Blocks.Table.new!(
           block_id: "fake_block_id",
           rows: [[Objects.RawText.new!(text: "Defaults")]],
           column_settings: List.duplicate(nil, 20)
         )
       end},
      {"blocks/table_numeric",
       fn ->
         Blocks.Table.new!(
           block_id: "fake_block_id",
           rows: [
             [
               Objects.RawText.new!(text: "Count"),
               Objects.RawNumber.new!(value: 42, text: "42 items"),
               Objects.RawNumber.new!(value: 0, text: "0")
             ],
             [Objects.RawNumber.new!(value: 3, text: "Three")]
           ],
           column_settings: [nil, Objects.ColumnSettings.new!(align: :right), nil]
         )
       end},
      {"blocks/table_text_at_limit",
       fn ->
         Blocks.Table.new!(
           block_id: "fake_block_id",
           rows: [[Objects.RawNumber.new!(value: 1, text: String.duplicate("😀", 10_000))]]
         )
       end},
      {"messages/message_table_total_at_limit",
       fn ->
         Slackblocks.Message.new!(
           channel: "C123",
           blocks: [
             Blocks.Table.new!(
               block_id: "fake_block_id",
               rows: [[Objects.RawText.new!(text: String.duplicate("😀", 5000))]]
             ),
             Blocks.Table.new!(
               block_id: "fake_block_id",
               rows: [[Objects.RawNumber.new!(value: 1, text: String.duplicate("😀", 5000))]]
             )
           ]
         )
       end},
      {"blocks/table_ragged_rows",
       fn ->
         Blocks.Table.new!(
           rows: [
             [
               Objects.RawText.new!(text: "Header A"),
               Objects.RawText.new!(text: "Header B")
             ],
             [Objects.RawText.new!(text: "Only one cell")]
           ],
           block_id: "fake_block_id"
         )
       end},
      {"blocks/task_card_block",
       fn ->
         Blocks.TaskCard.new!(
           task_id: "task_1",
           title: "Fetching weather data",
           output:
             Blocks.RichText.new!(
               elements: [
                 RichText.Section.new!(
                   elements: [
                     RichText.Text.new!(text: "Found weather data for Chicago from 2 sources")
                   ]
                 )
               ],
               block_id: "task_output"
             ),
           sources: [
             Objects.UrlSource.new!(url: "https://weather.com/", text: "weather.com"),
             Objects.UrlSource.new!(
               url: "https://www.accuweather.com/",
               text: "accuweather.com"
             )
           ],
           status: :in_progress,
           block_id: "fake_block_id"
         )
       end},
      {"blocks/video_block_basic",
       fn ->
         Blocks.Video.new!(
           alt_text: "alt",
           thumbnail_url: "https://example.com/t.png",
           title: Objects.PlainText.new!(text: "Title"),
           video_url: "https://example.com/v.mp4",
           block_id: "b1"
         )
       end},
      {"blocks/video_block_full",
       fn ->
         Blocks.Video.new!(
           alt_text: "How to use Slack",
           thumbnail_url: "https://example.com/thumb.png",
           title: Objects.PlainText.new!(text: "Getting Started"),
           video_url: "https://example.com/video.mp4",
           block_id: "video_1",
           author_name: "Slack",
           description: Objects.PlainText.new!(text: "A short intro"),
           provider_icon_url: "https://example.com/icon.png",
           provider_name: "YouTube",
           title_url: "https://example.com"
         )
       end},
      {"elements/button_agent_prompt",
       fn -> Elements.Button.new!(text: "Summarize", agent_prompt: "Summarize this incident.") end},
      {"elements/button_agent_prompt_display",
       fn ->
         Elements.Button.new!(
           text: "Summarize",
           action_id: "summarize",
           agent_prompt: "Summarize this incident.",
           agent_prompt_display: String.duplicate("x", 80)
         )
       end},
      {"elements/button_agent_prompt_at_limit",
       fn ->
         Elements.Button.new!(text: "Summarize", agent_prompt: String.duplicate("😀", 4000))
       end},
      {"elements/button_agent_prompt_empty",
       fn ->
         Elements.Button.new!(text: "Summarize", agent_prompt: "", agent_prompt_display: "")
       end},
      {"elements/button_basic",
       fn ->
         Elements.Button.new!(
           text: Objects.PlainText.new!(text: "Click Me"),
           action_id: "button",
           value: "click_me"
         )
       end},
      {"elements/button_without_action_id",
       fn ->
         Elements.Button.new!(
           text: Objects.PlainText.new!(text: "Click Me"),
           value: "click_me"
         )
       end},
      {"elements/button_link",
       fn ->
         Elements.Button.new!(
           text: Objects.PlainText.new!(text: "Link!"),
           action_id: "button",
           url: "https://ndl.im/"
         )
       end},
      {"elements/button_style",
       fn ->
         Elements.Button.new!(
           text: Objects.PlainText.new!(text: "Load"),
           action_id: "button",
           value: "im_a_style_button",
           style: :primary
         )
       end},
      {"elements/button_text_at_limit",
       fn ->
         Elements.Button.new!(
           text: Objects.PlainText.new!(text: String.duplicate("x", 75)),
           action_id: "button"
         )
       end},
      {"elements/checkbox_basic",
       fn ->
         Elements.Checkboxes.new!(
           action_id: "and...action",
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             )
           ],
           initial_options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             )
           ]
         )
       end},
      {"elements/date_picker_basic",
       fn ->
         Elements.DatePicker.new!(
           action_id: "datepicker",
           initial_date: "1970-01-01",
           placeholder: Objects.PlainText.new!(text: "Pick a date")
         )
       end},
      {"elements/datetime_picker_basic",
       fn ->
         Elements.DateTimePicker.new!(
           action_id: "datetime_picker",
           initial_date_time: 1_628_633_830
         )
       end},
      {"elements/email_input_basic",
       fn ->
         Elements.EmailInput.new!(
           action_id: "email_input",
           placeholder: Objects.PlainText.new!(text: "Enter your email")
         )
       end},
      {"elements/file_input_basic",
       fn ->
         Elements.FileInput.new!(
           action_id: "file_input_action_id_1",
           filetypes: ["jpg", "png"],
           max_files: 5
         )
       end},
      {"elements/image_basic",
       fn ->
         Elements.Image.new!(
           alt_text: "Logo for ndl.im",
           image_url: "https://ndl.im/img/logo.png"
         )
       end},
      {"elements/image_slack_file_id",
       fn ->
         Elements.Image.new!(
           alt_text: "An incredibly cute kitten.",
           slack_file: Objects.SlackFile.new!(id: "F0123ABC456")
         )
       end},
      {"elements/image_slack_file_url",
       fn ->
         Elements.Image.new!(
           alt_text: "An incredibly cute kitten.",
           slack_file:
             Objects.SlackFile.new!(
               url: "https://files.slack.com/files-pri/T0123456-F0123456/xyz.png"
             )
         )
       end},
      {"elements/multi_select_channel",
       fn ->
         Elements.ChannelMultiSelect.new!(
           action_id: "multi_channels_select",
           placeholder: Objects.PlainText.new!(text: "Select channels")
         )
       end},
      {"elements/multi_select_conversation",
       fn ->
         Elements.ConversationMultiSelect.new!(
           action_id: "multi_conversations_select",
           placeholder: Objects.PlainText.new!(text: "Select conversations")
         )
       end},
      {"elements/multi_select_external",
       fn ->
         Elements.ExternalMultiSelect.new!(
           action_id: "multi_external_select",
           min_query_length: 3,
           placeholder: Objects.PlainText.new!(text: "Select items")
         )
       end},
      {"elements/multi_select_static",
       fn ->
         Elements.StaticMultiSelect.new!(
           action_id: "multi_static_select",
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             )
           ],
           placeholder: Objects.PlainText.new!(text: "Select one or more")
         )
       end},
      {"elements/multi_select_user",
       fn ->
         Elements.UserMultiSelect.new!(
           action_id: "multi_users_select",
           placeholder: Objects.PlainText.new!(text: "Select one or more users")
         )
       end},
      {"elements/multi_select_user_with_initial_users",
       fn ->
         Elements.UserMultiSelect.new!(
           action_id: "multi_users_select",
           initial_users: ["U064B5H1309", "U063JR973UP"],
           placeholder: Objects.PlainText.new!(text: "Select one or more users")
         )
       end},
      {"elements/number_input_basic",
       fn ->
         Elements.NumberInput.new!(
           action_id: "number_input",
           is_decimal_allowed: false
         )
       end},
      {"elements/number_input_bounds",
       fn ->
         Elements.NumberInput.new!(
           is_decimal_allowed: true,
           action_id: "bounds",
           min_value: -1.5,
           max_value: 10.25
         )
       end},
      {"elements/number_input_scientific_bounds",
       fn ->
         Elements.NumberInput.new!(
           is_decimal_allowed: true,
           min_value: "0.1000",
           max_value: "1e-1"
         )
       end},
      {"elements/number_input_large_exponent",
       fn ->
         Elements.NumberInput.new!(
           is_decimal_allowed: true,
           min_value: "1e309",
           max_value: "2e309"
         )
       end},
      {"elements/overflow_menu_basic",
       fn ->
         Elements.Overflow.new!(
           action_id: "overflow",
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "C"),
               value: "C"
             )
           ]
         )
       end},
      {"elements/plaintext_input_basic",
       fn ->
         Elements.PlainTextInput.new!(
           action_id: "plaintext_input",
           placeholder: Objects.PlainText.new!(text: "Enter your plain text")
         )
       end},
      {"elements/radio_button_group_basic",
       fn ->
         Elements.RadioButtons.new!(
           action_id: "radio_buttons",
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "C"),
               value: "C"
             )
           ],
           initial_option:
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             )
         )
       end},
      {"elements/rich_text_input_basic",
       fn ->
         Elements.RichTextInput.new!(
           action_id: "action_id",
           initial_value:
             Blocks.RichText.new!(
               elements: [
                 RichText.Section.new!(elements: [RichText.Text.new!(text: "I'm rich")])
               ]
             ),
           focus_on_load: false,
           placeholder: Objects.PlainText.new!(text: "Hello")
         )
       end},
      {"elements/select_menu_channel",
       fn ->
         Elements.ChannelSelect.new!(
           action_id: "channels_select",
           placeholder: Objects.PlainText.new!(text: "Select a channel")
         )
       end},
      {"elements/select_menu_conversation",
       fn ->
         Elements.ConversationSelect.new!(
           action_id: "conversations_select",
           placeholder: Objects.PlainText.new!(text: "Select one conversation")
         )
       end},
      {"elements/select_menu_external",
       fn ->
         Elements.ExternalSelect.new!(
           action_id: "external_select",
           min_query_length: 4,
           placeholder: Objects.PlainText.new!(text: "Select one item")
         )
       end},
      {"elements/select_menu_static",
       fn ->
         Elements.StaticSelect.new!(
           action_id: "static_select",
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "C"),
               value: "C"
             )
           ],
           placeholder: Objects.PlainText.new!(text: "Select one item")
         )
       end},
      {"elements/select_menu_user",
       fn ->
         Elements.UserSelect.new!(
           action_id: "users_select",
           placeholder: Objects.PlainText.new!(text: "Select one user")
         )
       end},
      {"elements/timepicker_basic",
       fn ->
         Elements.TimePicker.new!(
           action_id: "timepicker",
           initial_time: "12:00",
           timezone: "Australia/Sydney",
           placeholder: Objects.PlainText.new!(text: "Select your time")
         )
       end},
      {"elements/url_input_basic", fn -> Elements.UrlInput.new!(action_id: "url_text_input") end},
      {"elements/url_source_basic",
       fn ->
         Objects.UrlSource.new!(
           url: "https://docs.slack.dev/",
           text: "Slack API docs"
         )
       end},
      {"elements/workflow_button_basic",
       fn ->
         Elements.WorkflowButton.new!(
           text: Objects.PlainText.new!(text: "Run Your Workflow"),
           workflow:
             Objects.Workflow.new!(
               trigger:
                 Objects.Trigger.new!(
                   url:
                     "https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
                   customizable_input_parameters: [
                     Objects.InputParameter.new!(name: "name_a", value: "value_a"),
                     Objects.InputParameter.new!(name: "name_b", value: "value_b")
                   ]
                 )
             ),
           action_id: "run_workflow"
         )
       end},
      {"views/home_six_charts",
       fn ->
         Views.Home.new!(
           blocks:
             for index <- 0..5 do
               Blocks.DataVisualization.new!(
                 block_id: "chart_#{index}",
                 title: "Chart",
                 chart:
                   Objects.PieChart.new!(
                     segments: [Objects.ChartSegment.new!(label: "A", value: 1)]
                   )
               )
             end
         )
       end},
      {"messages/message_two_charts",
       fn ->
         Slackblocks.Message.new!(
           channel: "C123",
           blocks:
             for index <- 0..1 do
               Blocks.DataVisualization.new!(
                 block_id: "chart_#{index}",
                 title: "Chart",
                 chart:
                   Objects.PieChart.new!(
                     segments: [Objects.ChartSegment.new!(label: "A", value: 1)]
                   )
               )
             end
         )
       end},
      {"messages/message_basic",
       fn ->
         Slackblocks.Message.new!(
           channel: "#slackblocks",
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Hello, world!"),
               block_id: "fake_block_id"
             )
           ],
           text: "",
           mrkdwn: true
         )
       end},
      {"messages/message_basic_attachment",
       fn ->
         Slackblocks.Message.new!(
           channel: "#slackblocks",
           attachments: [
             Slackblocks.Attachment.new!(
               blocks: [
                 Blocks.Section.new!(
                   text: Objects.MarkdownText.new!(text: "Hello, world!"),
                   block_id: "block1"
                 )
               ],
               color: "#000000"
             )
           ],
           text: "",
           mrkdwn: true
         )
       end},
      {"messages/message_compound",
       fn ->
         Slackblocks.Message.new!(
           channel: "#slackblocks",
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Block, One"),
               block_id: "fake_block1"
             ),
             Blocks.Image.new!(
               image_url: "http://bit.ly/slack-block-test-image",
               alt_text: "crash",
               title: Objects.PlainText.new!(text: " "),
               block_id: "fake_block3"
             )
           ],
           attachments: [
             Slackblocks.Attachment.new!(
               blocks: [
                 Blocks.Section.new!(
                   text: Objects.MarkdownText.new!(text: "Block, One"),
                   block_id: "fake_block1"
                 )
               ],
               color: "#8800ff"
             ),
             Slackblocks.Attachment.new!(
               blocks: [
                 Blocks.Section.new!(
                   text: Objects.MarkdownText.new!(text: "Block, Two"),
                   block_id: "fake_block2"
                 ),
                 Blocks.Image.new!(
                   image_url: "http://bit.ly/slack-block-test-image",
                   alt_text: "crash",
                   title: Objects.PlainText.new!(text: " "),
                   block_id: "fake_block3"
                 )
               ],
               color: "#ffff00"
             )
           ],
           text: "",
           mrkdwn: true
         )
       end},
      {"messages/message_response",
       fn ->
         Slackblocks.MessageResponse.new!(
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Hello, world!"),
               block_id: "fake_block_id"
             )
           ],
           text: "",
           mrkdwn: true,
           replace_original: false,
           response_type: :ephemeral
         )
       end},
      {"messages/message_with_attachments",
       fn ->
         Slackblocks.Message.new!(
           channel: "#slackblocks",
           attachments: [
             Slackblocks.Attachment.new!(
               blocks: [
                 Blocks.Section.new!(
                   text: Objects.MarkdownText.new!(text: "Hello, world!"),
                   block_id: "fake_block_id"
                 )
               ],
               color: "#ffff00"
             )
           ],
           text: "",
           mrkdwn: true
         )
       end},
      {"messages/message_with_optional_arguments",
       fn ->
         Slackblocks.Message.new!(
           channel: "#slackblocks",
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Hello, world!"),
               block_id: "fake_block_id"
             )
           ],
           text: "",
           mrkdwn: true,
           unfurl_links: false,
           unfurl_media: false
         )
       end},
      {"messages/webhook_message_basic",
       fn ->
         Slackblocks.WebhookMessage.new!(
           blocks: [
             Blocks.Section.new!(
               text:
                 Objects.MarkdownText.new!(
                   text: "You wouldn't do ol' Hook in now, would you, lad?"
                 ),
               block_id: "fake_block_id"
             ),
             Blocks.Section.new!(
               text:
                 Objects.MarkdownText.new!(
                   text: "Well, all right... if you... say you're a codfish."
                 ),
               block_id: "fake_block_id"
             )
           ],
           response_type: :ephemeral,
           replace_original: true,
           unfurl_links: false,
           unfurl_media: false,
           metadata: %{
             "sender" => "Walt",
             "event_payload" => %{
               "type" => "markdown",
               "items" => [
                 %{"type" => "data_table"},
                 %{"type" => "markdown", "text" => String.duplicate("x", 12_001)}
               ]
             }
           }
         )
       end},
      {"messages/webhook_message_delete",
       fn ->
         Slackblocks.WebhookMessage.new!(
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "I'm a codfish."),
               block_id: "fake_block_id"
             ),
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Louder!"),
               block_id: "fake_block_id"
             )
           ],
           attachments: [
             Slackblocks.Attachment.new!(
               blocks: [
                 Blocks.Section.new!(
                   text: Objects.MarkdownText.new!(text: "I'M A CODFISH!"),
                   block_id: "fake_block_id"
                 )
               ]
             )
           ],
           response_type: :in_channel,
           delete_original: true,
           unfurl_links: true,
           unfurl_media: true,
           metadata: %{"sender" => "Walt"}
         )
       end},
      {"objects/confirmation_dialogue_basic",
       fn ->
         Objects.Confirmation.new!(
           title: Objects.PlainText.new!(text: "Maybe?"),
           text: Objects.PlainText.new!(text: "Would you like to play checkers?"),
           confirm: Objects.PlainText.new!(text: "Yes"),
           deny: Objects.PlainText.new!(text: "Nope!")
         )
       end},
      {"objects/conversation_filter_basic",
       fn ->
         Objects.ConversationFilter.new!(
           include: ["public", "mpim"],
           exclude_bot_users: true
         )
       end},
      {"objects/dispatch_action_configuration_basic",
       fn ->
         Objects.DispatchActionConfiguration.new!(trigger_actions_on: ["on_character_entered"])
       end},
      {"objects/input_parameter_basic",
       fn -> Objects.InputParameter.new!(name: "name", value: "value") end},
      {"objects/option_basic",
       fn ->
         Objects.Option.new!(
           text: Objects.PlainText.new!(text: "Canberra"),
           value: "canberra"
         )
       end},
      {"objects/option_group_basic",
       fn ->
         Objects.OptionGroup.new!(
           label: Objects.PlainText.new!(text: "Group A"),
           options: [
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "A"),
               value: "A"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "B"),
               value: "B"
             ),
             Objects.Option.new!(
               text: Objects.PlainText.new!(text: "C"),
               value: "C"
             )
           ]
         )
       end},
      {"objects/option_value_at_limit",
       fn ->
         Objects.Option.new!(
           text: Objects.PlainText.new!(text: "At limit"),
           value: String.duplicate("x", 150)
         )
       end},
      {"objects/text_markdown_basic", fn -> Objects.MarkdownText.new!(text: "hi") end},
      {"objects/text_markdown_verbatim",
       fn -> Objects.MarkdownText.new!(text: "hi", verbatim: true) end},
      {"objects/text_plaintext_basic", fn -> Objects.PlainText.new!(text: "hi") end},
      {"objects/text_plaintext_emoji", fn -> Objects.PlainText.new!(text: "hi", emoji: true) end},
      {"objects/trigger_basic",
       fn ->
         Objects.Trigger.new!(
           url: "https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
           customizable_input_parameters: [
             Objects.InputParameter.new!(name: "A", value: "A"),
             Objects.InputParameter.new!(name: "B", value: "B")
           ]
         )
       end},
      {"objects/workflow_basic",
       fn ->
         Objects.Workflow.new!(
           trigger:
             Objects.Trigger.new!(
               url: "https://slack.com/shortcuts/Ft012KXZK1MZ/8831723c452aac3e87c6d3219bebd44c",
               customizable_input_parameters: [
                 Objects.InputParameter.new!(name: "A", value: "A"),
                 Objects.InputParameter.new!(name: "B", value: "B")
               ]
             )
         )
       end},
      {"rich_text/rich_text_basic",
       fn ->
         RichText.Text.new!(
           text: "I am a bold rich text block!",
           style: RichText.Style.new!(bold: true, italic: true, strike: false)
         )
       end},
      {"rich_text/rich_text_channel_basic",
       fn ->
         RichText.Channel.new!(
           channel_id: "C0261C65XNY",
           style:
             RichText.Style.new!(
               bold: true,
               client_highlight: true,
               highlight: true,
               italic: false,
               strike: true,
               unlink: false
             )
         )
       end},
      {"rich_text/rich_text_code_block_basic",
       fn ->
         RichText.CodeBlock.new!(
           elements: [
             RichText.Text.new!(text: "\ndef hello_world():\n    print('hello, world')")
           ],
           border: 0
         )
       end},
      {"rich_text/rich_text_emoji_basic", fn -> RichText.Emoji.new!(name: "wave") end},
      {"rich_text/rich_text_link_basic",
       fn ->
         RichText.Link.new!(
           url: "https://google.com/",
           text: "Google",
           style: RichText.Style.new!(bold: true, code: true, italic: false, strike: true),
           unsafe: false
         )
       end},
      {"rich_text/rich_text_list_basic",
       fn ->
         RichText.List.new!(
           style: :bullet,
           elements: [
             RichText.Section.new!(elements: [RichText.Text.new!(text: "Oh")]),
             RichText.Section.new!(elements: [RichText.Text.new!(text: "Hi")]),
             RichText.Section.new!(elements: [RichText.Text.new!(text: "Mark")])
           ],
           indent: 0,
           offset: 0,
           border: 1
         )
       end},
      {"rich_text/rich_text_list_ordered",
       fn ->
         RichText.List.new!(
           style: :ordered,
           elements: [
             RichText.Section.new!(elements: [RichText.Text.new!(text: "Oh")]),
             RichText.Section.new!(elements: [RichText.Text.new!(text: "Hi")])
           ],
           indent: 1,
           offset: 2,
           border: 1
         )
       end},
      {"rich_text/rich_text_quote_basic",
       fn ->
         RichText.Quote.new!(
           elements: [
             RichText.Text.new!(text: "Great and good are seldom the same man")
           ],
           border: 1
         )
       end},
      {"rich_text/rich_text_section_basic",
       fn ->
         RichText.Section.new!(
           elements: [
             RichText.Text.new!(text: "The only true wisdom is in knowing you know nothing")
           ]
         )
       end},
      {"rich_text/rich_text_user_basic",
       fn ->
         RichText.User.new!(
           user_id: "DR36TNNLA",
           style:
             RichText.Style.new!(
               bold: true,
               client_highlight: true,
               highlight: true,
               italic: false,
               strike: true,
               unlink: false
             )
         )
       end},
      {"rich_text/rich_text_user_group_basic",
       fn ->
         RichText.UserGroup.new!(
           usergroup_id: "C01RGRU0RUK",
           style:
             RichText.Style.new!(
               bold: true,
               client_highlight: true,
               highlight: true,
               italic: false,
               strike: true,
               unlink: false
             )
         )
       end},
      {"views/hometab_view",
       fn ->
         Views.Home.new!(
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "Example Block"),
               block_id: "fake_id"
             )
           ]
         )
       end},
      {"views/modal_with_blocks",
       fn ->
         Views.Modal.new!(
           title: Objects.PlainText.new!(text: "Hello, world!"),
           blocks: [
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "first section block"),
               block_id: "1"
             ),
             Blocks.Divider.new!(block_id: "2"),
             Blocks.Section.new!(
               text: Objects.MarkdownText.new!(text: "second section block"),
               block_id: "3"
             )
           ],
           close: Objects.PlainText.new!(text: "Close button"),
           submit: Objects.PlainText.new!(text: "Submit button")
         )
       end},
      {"views/modal_without_blocks",
       fn ->
         Views.Modal.new!(
           title: Objects.PlainText.new!(text: "Empty"),
           blocks: []
         )
       end}
    ]
  end
end
