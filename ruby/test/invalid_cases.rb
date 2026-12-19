# Inputs for every case in spec/fixtures/invalid/manifest.json.
# Each case is constructed through the public Ruby API by FixtureDriver.
module InvalidCases
  IDS = %w[
    rich-text-color-value-empty
    rich-text-color-preformatted
    rich-text-file-file-id-empty
    rich-text-file-preformatted
    rich-text-canvas-message-unfurl-root-message-ts-empty
    rich-text-canvas-message-unfurl-root-message-channel-empty
    rich-text-canvas-message-unfurl-preformatted
    rich-text-file-text-empty
    rich-text-citation-file-id-empty
    rich-text-citation-descriptor-empty
    rich-text-citation-app-name-empty
    rich-text-citation-app-icon-url-empty
    rich-text-citation-display-name-empty
    rich-text-citation-title-empty
    rich-text-citation-snippet-empty
    rich-text-citation-url-empty
    rich-text-citation-text-empty
    rich-text-citation-channel-empty
    rich-text-citation-message-ts-empty
    rich-text-citation-memory-id-empty
    rich-text-file-url-empty

    rich-text-date-format-empty
    rich-text-date-timezone-empty
    rich-text-date-url-empty
    rich-text-date-fallback-empty
    rich-text-date-preformatted

    auth-provider-value-empty
    auth-provider-value-too-long
    auth-provider-name-empty
    auth-provider-name-too-long
    auth-provider-description-empty
    auth-provider-description-too-long
    auth-provider-connected-identity-empty
    auth-provider-connected-identity-too-long
    auth-provider-connected-context-empty
    auth-provider-connected-context-too-long
    auth-provider-icon-url-empty
    auth-provider-icon-url-too-long
    auth-provider-icon-url-http
    auth-provider-icon-url-userinfo
    auth-provider-icon-url-control
    auth-provider-icon-url-no-host
    auth-provider-auth-url-empty
    auth-provider-auth-url-too-long
    auth-provider-auth-url-http
    auth-provider-auth-url-userinfo
    auth-provider-auth-url-control
    auth-provider-auth-url-no-host
    auth-provider-disconnect-url-empty
    auth-provider-disconnect-url-too-long
    auth-provider-disconnect-url-http
    auth-provider-disconnect-url-userinfo
    auth-provider-disconnect-url-control
    auth-provider-disconnect-url-no-host
    auth-provider-icon-loopback
    auth-provider-localhost-prefix
    auth-provider-fallback-empty
    auth-provider-reserved-connect
    auth-provider-reserved-disconnect
    auth-provider-message-surface

    channel-tab-id-empty
    home-invalid-block-surface
    modal-invalid-block-surface
    layout-home-file
    home-markdown-total-too-long
    modal-markdown-total-too-long

    raw-number-empty-text
    layout-chart-three-items
    layout-nested-table-total

    layout-message-budget
    layout-view-budget

    layout-label-empty
    layout-label-too-long
    layout-rows-empty
    layout-too-many-rows
    layout-items-empty
    layout-too-many-items
    layout-markdown-child
    layout-direct-child
    layout-fallback-actions
    layout-wide-siblings
    layout-chart-half
    layout-depth-three
    layout-message-alert
    layout-modal-input-submit
    layout-three-charts

    external-query-negative
    external-multi-query-negative
    date-picker-invalid-format
    time-picker-invalid-format
    time-picker-invalid-range
    static-select-empty-options
    static-multi-select-empty-options
    static-select-empty-groups
    static-multi-select-empty-groups

    text-empty
    text-too-long
    disabled-reason-missing-flag
    disabled-reason-false
    disabled-reason-too-long
    button-agent-prompt-too-long
    button-agent-prompt-display-without-prompt
    button-action-id-too-long
    button-text-too-long
    button-url-too-long
    button-value-too-long
    confirmation-title-too-long
    confirmation-text-too-long
    confirmation-confirm-too-long
    confirmation-deny-too-long
    option-text-too-long
    option-value-too-long
    option-url-too-long
    option-description-too-long
    option-group-label-too-long
    option-group-empty
    option-group-too-many-options
    select-placeholder-too-long
    plain-text-input-placeholder-too-long
    email-input-placeholder-too-long
    url-input-placeholder-too-long
    number-input-placeholder-too-long
    date-picker-placeholder-too-long
    time-picker-placeholder-too-long
    rich-text-input-placeholder-too-long
    select-too-many-options
    select-too-many-option-groups
    overflow-empty
    overflow-too-many-options
    checkboxes-empty
    checkboxes-too-many-options
    radio-buttons-empty
    radio-buttons-too-many-options
    table-too-many-rows
    table-too-many-columns
    file-input-max-files-too-small
    file-input-max-files-too-large
    dispatch-action-no-triggers
    dispatch-action-missing-triggers
    dispatch-action-too-many-triggers
    plain-text-input-max-length-too-large
    actions-too-many-elements
    context-too-many-elements
    header-text-too-long
    image-url-too-long
    image-alt-text-too-long
    input-label-too-long
    input-hint-too-long
    markdown-too-long
    section-text-too-long
    section-too-many-fields
    section-field-too-long
    video-alt-text-too-long
    video-title-too-long
    video-author-name-too-long
    video-description-too-long
    video-provider-name-too-long
    message-channel-empty
    message-too-many-blocks
    message-too-many-attachments
    message-invalid-block-surface
    modal-input-requires-submit
    view-too-many-blocks
    view-private-metadata-too-long
    view-callback-id-too-long
    view-title-too-long
    view-close-too-long
    view-submit-too-long
    section-missing-content
    section-empty-fields
    static-select-options-and-groups
    image-url-and-slack-file
    number-bound-inverted-large-integer
    number-bound-inverted-long-fraction
    number-bound-hex
    number-bound-underscore
    number-bound-leading-space
    number-bound-trailing-space
    number-bound-nan
    number-bound-infinity
    external-multi-focus-false
    external-multi-focus-true
    plain-text-input-inverted-range
    number-input-inverted-range
    context-invalid-element
    input-invalid-element
    block-id-too-long
    button-accessibility-label-too-long
    workflow-button-text-too-long
    workflow-button-accessibility-label-too-long
    alert-text-too-long
    card-title-too-long
    card-subtitle-too-long
    card-body-too-long
    card-too-many-actions
    card-subtext-too-long
    carousel-empty
    carousel-too-many-cards
    container-title-too-long
    container-subtitle-too-long
    container-too-many-child-blocks
    context-actions-too-many-elements
    feedback-button-text-too-long
    feedback-button-value-too-long
    feedback-button-accessibility-label-too-long
    icon-button-too-many-visible-users
    icon-button-value-too-long
    icon-button-accessibility-label-too-long
    data-table-too-few-rows
    data-table-too-many-rows
    data-table-too-few-columns
    data-table-too-many-columns
    data-table-page-size-too-small
    data-table-page-size-too-large
    data-table-cell-text-empty
    table-layout-fallback-total-too-long
    table-content-too-long
    table-total-content-too-long
    data-table-content-too-long
    home-seven-charts
    home-layout-seventh-chart
    message-too-many-charts
    data-visualization-title-too-long
    pie-chart-empty
    pie-chart-too-many-segments
    chart-segment-label-too-long
    chart-segment-value-not-positive
    chart-series-empty
    chart-duplicate-point-labels
    chart-too-many-series
    data-series-name-too-long
    data-series-empty
    data-series-too-many-points
    data-point-label-too-long
    axis-categories-empty
    axis-too-many-categories
    axis-category-label-too-long
    axis-label-too-long
    plain-text-input-min-length-negative
    plain-text-input-min-length-too-large
    plain-text-input-max-length-too-small
    rich-text-input-min-lines-too-small
    rich-text-input-min-lines-too-large
    rich-text-input-max-lines-too-small
    rich-text-input-max-lines-too-large
    multi-select-max-selected-items-too-small
    conversation-filter-include-empty
    conversation-filter-unknown-include
    workflow-button-missing-action-id
    number-input-missing-decimal-flag
    slack-icon-missing-name
    slack-file-id-malformed
    image-element-url-too-long
    image-element-alt-text-too-long
    image-block-title-too-long
    image-block-url-and-slack-file
    image-block-missing-source
    container-no-child-blocks
    table-too-many-column-settings
    data-table-row-header-index-negative
    data-table-total-content-too-long
    markdown-total-too-long
    plan-missing-tasks
    plan-too-many-tasks
    plan-duplicate-task-ids
    task-card-missing-status
    task-card-pending-status
    rich-text-list-indent-negative
    rich-text-list-indent-too-large
    rich-text-list-offset-negative
    rich-text-list-border-negative
    rich-text-list-border-too-large
    rich-text-quote-border-negative
    rich-text-quote-border-too-large
    rich-text-preformatted-border-negative
    rich-text-preformatted-border-too-large
    video-thumbnail-url-too-long
    video-url-too-long
    video-title-url-too-long
    video-provider-icon-url-too-long
    view-external-id-too-long
    attachment-missing-blocks
  ].freeze

  module_function

  def for(id)
    case id
    when "rich-text-color-value-empty" then invalid_case("RichTextColor", {"type" => "color", "value" => ""})
    when "rich-text-color-preformatted" then invalid_case("RichTextCodeBlock", {"type" => "rich_text_preformatted", "elements" => [{"type" => "color", "value" => "#aBc"}]})
    when "rich-text-file-file-id-empty" then invalid_case("RichTextFile", {"type" => "file", "file_id" => ""})
    when "rich-text-file-preformatted" then invalid_case("RichTextCodeBlock", {"type" => "rich_text_preformatted", "elements" => [{"type" => "file", "file_id" => "F12345678"}]})
    when "rich-text-canvas-message-unfurl-root-message-ts-empty" then invalid_case("RichTextCanvasMessageUnfurl", {"type" => "canvas_message_unfurl", "root_message_ts" => "", "root_message_channel" => "C12345678"})
    when "rich-text-canvas-message-unfurl-root-message-channel-empty" then invalid_case("RichTextCanvasMessageUnfurl", {"type" => "canvas_message_unfurl", "root_message_ts" => "1797026400.123456", "root_message_channel" => ""})
    when "rich-text-canvas-message-unfurl-preformatted" then invalid_case("RichTextCodeBlock", {"type" => "rich_text_preformatted", "elements" => [{"type" => "canvas_message_unfurl", "root_message_ts" => "1797026400.123456", "root_message_channel" => "C12345678"}]})
    when "rich-text-file-text-empty" then invalid_case("RichTextFile", {"type" => "file", "file_id" => "F12345678", "text" => ""})
    when "rich-text-citation-file-id-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "file", "file_id" => "", "descriptor" => "Brief"}})
    when "rich-text-citation-descriptor-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "file", "file_id" => "F12345678", "descriptor" => ""}})
    when "rich-text-citation-app-name-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "external", "app_name" => "", "app_icon_url" => "https://example.com/icon.png"}})
    when "rich-text-citation-app-icon-url-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "external", "app_name" => "Docs", "app_icon_url" => ""}})
    when "rich-text-citation-display-name-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "web", "display_name" => "", "title" => "Guide", "snippet" => "Read the guide"}})
    when "rich-text-citation-title-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "web", "display_name" => "Slack", "title" => "", "snippet" => "Read the guide"}})
    when "rich-text-citation-snippet-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "web", "display_name" => "Slack", "title" => "Guide", "snippet" => ""}})
    when "rich-text-citation-url-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "", "text" => "Developer documentation", "details" => {"citation_type" => "web", "display_name" => "Slack", "title" => "Guide", "snippet" => "Read the guide"}})
    when "rich-text-citation-text-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "", "details" => {"citation_type" => "web", "display_name" => "Slack", "title" => "Guide", "snippet" => "Read the guide"}})
    when "rich-text-citation-channel-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "message", "channel" => "", "message_ts" => "1701000042.010000"}})
    when "rich-text-citation-message-ts-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "message", "channel" => "C12345678", "message_ts" => ""}})
    when "rich-text-citation-memory-id-empty" then invalid_case("RichTextCitation", {"type" => "citation", "url" => "https://docs.slack.dev/", "text" => "Developer documentation", "details" => {"citation_type" => "memory", "memory_id" => ""}})
    when "rich-text-file-url-empty" then invalid_case("RichTextFile", {"type" => "file", "file_id" => "F12345678", "url" => ""})

    when "rich-text-date-format-empty" then invalid_case("RichTextDate", {"type" => "date", "timestamp" => 0, "format" => ""})
    when "rich-text-date-timezone-empty" then invalid_case("RichTextDate", {"type" => "date", "timestamp" => 0, "format" => "{date_short}", "timezone" => ""})
    when "rich-text-date-url-empty" then invalid_case("RichTextDate", {"type" => "date", "timestamp" => 0, "format" => "{date_short}", "url" => ""})
    when "rich-text-date-fallback-empty" then invalid_case("RichTextDate", {"type" => "date", "timestamp" => 0, "format" => "{date_short}", "fallback" => ""})
    when "rich-text-date-preformatted" then invalid_case("RichTextCodeBlock", {"type" => "rich_text_preformatted", "elements" => [{"type" => "date", "timestamp" => 0, "format" => "{date_short}"}]})

    when "auth-provider-value-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false))
    when "auth-provider-value-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "😀" * 151, "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false))
    when "auth-provider-name-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", ""), "is_connected", false))
    when "auth-provider-name-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "😀" * 76), "is_connected", false))
    when "auth-provider-description-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "description", map("type", "plain_text", "text", "")))
    when "auth-provider-description-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "description", map("type", "plain_text", "text", "😀" * 151)))
    when "auth-provider-connected-identity-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_identity", map("type", "plain_text", "text", "")))
    when "auth-provider-connected-identity-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_identity", map("type", "plain_text", "text", "😀" * 76)))
    when "auth-provider-connected-context-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_context", map("type", "plain_text", "text", "")))
    when "auth-provider-connected-context-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "connected_context", map("type", "plain_text", "text", "😀" * 76)))
    when "auth-provider-icon-url-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", ""))
    when "auth-provider-icon-url-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
    when "auth-provider-icon-url-http" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "http://example.com/connect"))
    when "auth-provider-icon-url-userinfo" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://user@example.com"))
    when "auth-provider-icon-url-control" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https://example.com/\n"))
    when "auth-provider-icon-url-no-host" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "https:///connect"))
    when "auth-provider-auth-url-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", ""))
    when "auth-provider-auth-url-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
    when "auth-provider-auth-url-http" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "http://example.com/connect"))
    when "auth-provider-auth-url-userinfo" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://user@example.com"))
    when "auth-provider-auth-url-control" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https://example.com/\n"))
    when "auth-provider-auth-url-no-host" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "https:///connect"))
    when "auth-provider-disconnect-url-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", ""))
    when "auth-provider-disconnect-url-too-long" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"))
    when "auth-provider-disconnect-url-http" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "http://example.com/connect"))
    when "auth-provider-disconnect-url-userinfo" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://user@example.com"))
    when "auth-provider-disconnect-url-control" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https://example.com/\n"))
    when "auth-provider-disconnect-url-no-host" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "disconnect_url", "https:///connect"))
    when "auth-provider-icon-loopback" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "icon_url", "http://localhost/icon"))
    when "auth-provider-localhost-prefix" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "auth_url", "http://localhost.evil.example/"))
    when "auth-provider-fallback-empty" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "fallback", items))
    when "auth-provider-reserved-connect" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "accessory", map("type", "overflow", "action_id", "auth_provider_connect", "options", items(map("text", map("type", "plain_text", "text", "Account"), "value", "account"), map("text", map("type", "plain_text", "text", "Settings"), "value", "settings")))))
    when "auth-provider-reserved-disconnect" then invalid_case("AuthProviderBlock", map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false, "accessory", map("type", "overflow", "action_id", "auth_provider_disconnect", "options", items(map("text", map("type", "plain_text", "text", "Account"), "value", "account"), map("text", map("type", "plain_text", "text", "Settings"), "value", "settings")))))
    when "auth-provider-message-surface" then invalid_case("MessagePayload", map("channel", "C123", "blocks", items(map("type", "auth_provider", "value", "github", "name", map("type", "plain_text", "text", "GitHub"), "is_connected", false))))

    when "channel-tab-id-empty" then invalid_case("RichTextChannel", {"type" => "channel", "channel_id" => "C0261C65XNY", "tab_id" => ""})
    when "home-invalid-block-surface" then invalid_case("HomeTabView", map("type", "home", "blocks", items(map("type", "file", "external_id", "synthetic", "source", "remote"))))
    when "modal-invalid-block-surface" then invalid_case("ModalView", map("type", "modal", "title", map("type", "plain_text", "text", "Surface updates"), "blocks", items(map("type", "file", "external_id", "synthetic", "source", "remote"))))
    when "layout-home-file" then invalid_case("HomeTabView", map("type", "home", "blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "file", "external_id", "synthetic", "source", "remote"))))), "block_id", "layout"))))
    when "home-markdown-total-too-long" then invalid_case("HomeTabView", map("type", "home", "blocks", items(map("type", "markdown", "text", "😀" * 6000, "block_id", "first"), map("type", "markdown", "text", "😀" * 6001, "block_id", "second"))))
    when "modal-markdown-total-too-long" then invalid_case("ModalView", map("type", "modal", "title", map("type", "plain_text", "text", "Surface updates"), "blocks", items(map("type", "markdown", "text", "😀" * 6000, "block_id", "first"), map("type", "markdown", "text", "😀" * 6001, "block_id", "second"))))

    when "raw-number-empty-text" then invalid_case("RawNumber", map("type", "raw_number", "value", 0, "text", ""))
    when "layout-chart-three-items" then invalid_case("LayoutRow", map("items", items(map("block", map("type", "divider")), map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))), map("block", map("type", "divider")))))
    when "layout-nested-table-total" then invalid_case("MessagePayload", map("channel", "C123", "blocks", items(map("type", "container", "title", map("type", "plain_text", "text", "Group"), "child_blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "data_table", "rows", items(items(map("type", "raw_text", "text", "H")), items(map("type", "raw_text", "text", "x" * 10000))), "caption", "Data")))))), map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "data_table", "rows", items(items(map("type", "raw_text", "text", "H")), items(map("type", "raw_text", "text", "x" * 10000))), "caption", "Data")))))))))))

    when "layout-message-budget" then invalid_case("MessagePayload", map("channel", "C123", "blocks", copies(51, ->(index) { map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider")))))) })))
    when "layout-view-budget" then invalid_case("HomeTabView", map("type", "home", "blocks", copies(101, ->(index) { map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider")))))) })))

    when "layout-label-empty" then invalid_case("LayoutBlock", map("type", "layout", "label", "", "rows", items(map("items", items(map("block", map("type", "divider")))))))
    when "layout-label-too-long" then invalid_case("LayoutBlock", map("type", "layout", "label", "😀" * 151, "rows", items(map("items", items(map("block", map("type", "divider")))))))
    when "layout-rows-empty" then invalid_case("LayoutBlock", map("type", "layout", "label", "Layout", "rows", items))
    when "layout-too-many-rows" then invalid_case("LayoutBlock", map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider")))), map("items", items(map("block", map("type", "divider")))), map("items", items(map("block", map("type", "divider")))), map("items", items(map("block", map("type", "divider")))), map("items", items(map("block", map("type", "divider")))), map("items", items(map("block", map("type", "divider")))))))
    when "layout-items-empty" then invalid_case("LayoutRow", map("items", items))
    when "layout-too-many-items" then invalid_case("LayoutRow", map("items", items(map("block", map("type", "divider")), map("block", map("type", "divider")), map("block", map("type", "divider")), map("block", map("type", "divider")))))
    when "layout-markdown-child" then invalid_case("LayoutItem", map("block", map("type", "markdown", "text", "No")))
    when "layout-direct-child" then invalid_case("LayoutItem", map("block", map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider"))))))))
    when "layout-fallback-actions" then invalid_case("LayoutBlock", map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider"))))), "fallback", items(map("type", "actions", "elements", items(map("type", "button", "text", map("type", "plain_text", "text", "Go")))))))
    when "layout-wide-siblings" then invalid_case("LayoutRow", map("items", items(map("block", map("type", "carousel", "elements", items(map("type", "card", "title", map("type", "plain_text", "text", "Card"))))), map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))))))
    when "layout-chart-half" then invalid_case("LayoutRow", map("items", items(map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))), map("block", map("type", "divider")))))
    when "layout-depth-three" then invalid_case("LayoutBlock", map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "container", "title", plain("Container"), "child_blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "divider"))))))))))))))
    when "layout-message-alert" then invalid_case("MessagePayload", map("channel", "C123", "blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "alert", "text", map("type", "plain_text", "text", "Modal only"))))))))))
    when "layout-modal-input-submit" then invalid_case("ModalView", map("type", "modal", "title", map("type", "plain_text", "text", "Input"), "blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "input", "label", map("type", "plain_text", "text", "Name"), "element", map("type", "plain_text_input", "action_id", "name"))))))))))
    when "layout-three-charts" then invalid_case("MessagePayload", map("channel", "C123", "blocks", items(map("type", "layout", "label", "Layout", "rows", items(map("items", items(map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))))), map("items", items(map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))))), map("items", items(map("block", map("type", "data_visualization", "title", "Chart", "chart", map("type", "pie", "segments", items(map("label", "One", "value", 1))))))))))))

    when "text-empty" then invalid_case("PlainText", text_object("plain_text", ""))
    when "text-too-long" then invalid_case("PlainText", text_object("plain_text", repeated("x", 3001)))
    when "disabled-reason-missing-flag" then typed("Button", "button", "text", plain("Approve"), "disabled_reason", plain("Pending"))
    when "disabled-reason-false" then typed("Button", "button", "text", plain("Approve"), "disabled", false, "disabled_reason", plain("Pending"))
    when "disabled-reason-too-long" then typed("Button", "button", "text", plain("Approve"), "disabled", true, "disabled_reason", plain(repeated("😀", 151)))
    when "button-agent-prompt-too-long" then typed("Button", "button", "text", plain("A"), "agent_prompt", repeated("😀", 4001))
    when "button-agent-prompt-display-without-prompt" then typed("Button", "button", "text", plain("A"), "agent_prompt_display", "")
    when "button-action-id-too-long" then typed("Button", "button", "text", plain("A"), "action_id", repeated("x", 256))
    when "button-text-too-long" then typed("Button", "button", "text", plain(repeated("x", 76)), "action_id", "a")
    when "button-url-too-long" then typed("Button", "button", "text", plain("A"), "action_id", "a", "url", repeated("x", 3001))
    when "button-value-too-long" then typed("Button", "button", "text", plain("A"), "action_id", "a", "value", repeated("x", 2001))
    when "confirmation-title-too-long" then confirmation(repeated("x", 101), "Text", "Yes", "No")
    when "confirmation-text-too-long" then confirmation("Title", repeated("x", 301), "Yes", "No")
    when "confirmation-confirm-too-long" then confirmation("Title", "Text", repeated("x", 31), "No")
    when "confirmation-deny-too-long" then confirmation("Title", "Text", "Yes", repeated("x", 31))
    when "option-text-too-long" then invalid_case("Option", option(repeated("x", 76), "a"))
    when "option-value-too-long" then invalid_case("Option", option("A", repeated("x", 151)))
    when "option-url-too-long" then invalid_case("Option", map("text", plain("A"), "value", "a", "url", repeated("🙂", 3001)))
    when "option-description-too-long" then invalid_case("Option", map("text", plain("A"), "value", "a", "description", plain(repeated("x", 76))))
    when "option-group-label-too-long" then option_group_case(repeated("x", 76), items(option("A", "a")))
    when "option-group-empty" then option_group_case("Group", items)
    when "option-group-too-many-options" then option_group_case("Group", copies(101, ->(index) { option("A", "a") }))
    when "select-placeholder-too-long" then typed("StaticSelect", "static_select", "action_id", "a", "options", items(option("A", "a")), "placeholder", plain(repeated("x", 151)))
    when "plain-text-input-placeholder-too-long" then typed("PlainTextInput", "plain_text_input", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "email-input-placeholder-too-long" then typed("EmailInputElement", "email_text_input", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "url-input-placeholder-too-long" then typed("UrlInputElement", "url_text_input", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "number-input-placeholder-too-long" then typed("NumberInput", "number_input", "action_id", "a", "is_decimal_allowed", false, "placeholder", plain(repeated("x", 151)))
    when "date-picker-placeholder-too-long" then typed("DatePickerElement", "datepicker", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "time-picker-placeholder-too-long" then typed("TimePickerElement", "timepicker", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "rich-text-input-placeholder-too-long" then typed("RichTextInputElement", "rich_text_input", "action_id", "a", "placeholder", plain(repeated("x", 151)))
    when "select-too-many-options" then typed("StaticSelect", "static_select", "action_id", "a", "options", copies(101, ->(index) { option("A", "a") }))
    when "select-too-many-option-groups" then typed("StaticSelect", "static_select", "action_id", "a", "option_groups", copies(101, ->(index) { map("label", plain("Group"), "options", items(option("A", "a"))) }))
    when "overflow-empty" then typed("Overflow", "overflow", "action_id", "a", "options", items)
    when "overflow-too-many-options" then typed("Overflow", "overflow", "action_id", "a", "options", copies(6, ->(index) { option("A", "a") }))
    when "checkboxes-empty" then typed("Checkboxes", "checkboxes", "action_id", "a", "options", items)
    when "checkboxes-too-many-options" then typed("Checkboxes", "checkboxes", "action_id", "a", "options", copies(11, ->(index) { option("A", "a") }))
    when "radio-buttons-empty" then typed("RadioButtons", "radio_buttons", "action_id", "a", "options", items)
    when "radio-buttons-too-many-options" then typed("RadioButtons", "radio_buttons", "action_id", "a", "options", copies(11, ->(index) { option("A", "a") }))
    when "table-too-many-rows" then typed("TableBlock", "table", "rows", copies(101, ->(index) { items(raw_text("A")) }))
    when "table-too-many-columns" then typed("TableBlock", "table", "rows", items(copies(21, ->(index) { raw_text("A") })))
    when "file-input-max-files-too-small" then typed("FileInput", "file_input", "action_id", "a", "max_files", 0)
    when "file-input-max-files-too-large" then typed("FileInput", "file_input", "action_id", "a", "max_files", 11)
    when "dispatch-action-no-triggers" then invalid_case("DispatchActionConfiguration", map("trigger_actions_on", items))
    when "dispatch-action-missing-triggers" then invalid_case("DispatchActionConfiguration", map)
    when "dispatch-action-too-many-triggers" then invalid_case("DispatchActionConfiguration", map("trigger_actions_on", items("on_enter_pressed", "on_character_entered", "on_enter_pressed")))
    when "plain-text-input-max-length-too-large" then typed("PlainTextInput", "plain_text_input", "action_id", "a", "max_length", 3001)
    when "actions-too-many-elements" then typed("ActionsBlock", "actions", "elements", copies(26, ->(index) { button }))
    when "context-too-many-elements" then typed("ContextBlock", "context", "elements", copies(11, ->(index) { mrkdwn("A") }))
    when "header-text-too-long" then typed("HeaderBlock", "header", "text", plain(repeated("x", 151)))
    when "image-url-too-long" then typed("ImageBlock", "image", "image_url", repeated("x", 3001), "alt_text", "Alt")
    when "image-alt-text-too-long" then typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "alt_text", repeated("x", 2001))
    when "input-label-too-long" then typed("InputBlock", "input", "label", plain(repeated("x", 2001)), "element", input_element)
    when "input-hint-too-long" then typed("InputBlock", "input", "label", plain("Label"), "hint", plain(repeated("x", 2001)), "element", input_element)
    when "markdown-too-long" then typed("MarkdownBlock", "markdown", "text", repeated("x", 12001))
    when "section-text-too-long" then typed("SectionBlock", "section", "text", mrkdwn(repeated("x", 3001)))
    when "section-too-many-fields" then typed("SectionBlock", "section", "fields", copies(11, ->(index) { mrkdwn("x") }))
    when "section-field-too-long" then typed("SectionBlock", "section", "fields", items(mrkdwn(repeated("x", 2001))))
    when "video-alt-text-too-long" then invalid_video("alt_text", repeated("x", limit("video.alt_text.max_length") + 1))
    when "video-title-too-long" then invalid_video("title", plain(repeated("x", 201)))
    when "video-author-name-too-long" then invalid_video("author_name", repeated("x", 51))
    when "video-description-too-long" then invalid_video("description", plain(repeated("x", 201)))
    when "video-provider-name-too-long" then invalid_video("provider_name", repeated("x", 51))
    when "message-channel-empty" then invalid_case("Message", map("channel", ""))
    when "message-too-many-blocks" then invalid_case("Message", map("channel", "C123", "blocks", copies(51, ->(index) { divider })))
    when "message-too-many-attachments" then invalid_case("Message", map("channel", "C123", "attachments", copies(101, ->(index) { map("blocks", items(divider)) })))
    when "message-invalid-block-surface" then invalid_case("Message", map("channel", "C123", "blocks", items(obj("alert", "text", plain("Modal only")))))
    when "modal-input-requires-submit" then typed("Modal", "modal", "title", plain("Missing submit"), "blocks", items(input_block))
    when "view-too-many-blocks" then typed("HomeTab", "home", "blocks", copies(101, ->(index) { divider }))
    when "view-private-metadata-too-long" then typed("HomeTab", "home", "blocks", items(divider), "private_metadata", repeated("x", 3001))
    when "view-callback-id-too-long" then typed("HomeTab", "home", "blocks", items(divider), "callback_id", repeated("x", 256))
    when "view-title-too-long" then typed("Modal", "modal", "title", plain(repeated("x", 25)), "blocks", items(divider))
    when "view-close-too-long" then typed("Modal", "modal", "title", plain("Title"), "close", plain(repeated("x", 25)), "blocks", items(divider))
    when "view-submit-too-long" then typed("Modal", "modal", "title", plain("Title"), "submit", plain(repeated("x", 25)), "blocks", items(divider))
    when "section-missing-content" then typed("SectionBlock", "section")
    when "section-empty-fields" then typed("SectionBlock", "section", "fields", items)
    when "static-select-options-and-groups" then typed("StaticSelect", "static_select", "action_id", "a", "options", items(option("A", "a")), "option_groups", items(map("label", plain("A"), "options", items(option("B", "b")))))
    when "image-url-and-slack-file" then typed("ImageElement", "image", "alt_text", "image", "image_url", "https://example.com/image.png", "slack_file", map("id", "F0123ABC456"))
    when "number-bound-inverted-large-integer" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "9007199254740993", "max_value", "9007199254740992")
    when "number-bound-inverted-long-fraction" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "0.10000000000000001", "max_value", "0.1")
    when "number-bound-hex" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "0x10")
    when "number-bound-underscore" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "1_000")
    when "number-bound-leading-space" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", " 1")
    when "number-bound-trailing-space" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "1 ")
    when "number-bound-nan" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "NaN")
    when "number-bound-infinity" then typed("NumberInput", "number_input", "is_decimal_allowed", true, "min_value", "Infinity")
    when "external-multi-focus-false" then typed("ExternalMultiSelectElement", "multi_external_select", "focus_on_load", false)
    when "external-multi-focus-true" then typed("ExternalMultiSelectElement", "multi_external_select", "focus_on_load", true)
    when "external-query-negative" then typed("ExternalSelectElement", "external_select", "min_query_length", -1)
    when "external-multi-query-negative" then typed("ExternalMultiSelectElement", "multi_external_select", "min_query_length", -1)
    when "date-picker-invalid-format" then typed("DatePickerElement", "datepicker", "initial_date", "February 29, 2028")
    when "time-picker-invalid-format" then typed("TimePickerElement", "timepicker", "initial_time", "9:00")
    when "time-picker-invalid-range" then typed("TimePickerElement", "timepicker", "initial_time", "25:99")
    when "static-select-empty-options" then typed("StaticSelectElement", "static_select", "options", [])
    when "static-multi-select-empty-options" then typed("StaticMultiSelectElement", "multi_static_select", "options", [])
    when "static-select-empty-groups" then typed("StaticSelectElement", "static_select", "option_groups", [])
    when "static-multi-select-empty-groups" then typed("StaticMultiSelectElement", "multi_static_select", "option_groups", [])
    when "plain-text-input-inverted-range" then typed("PlainTextInput", "plain_text_input", "min_length", 20, "max_length", 10)
    when "number-input-inverted-range" then typed("NumberInput", "number_input", "action_id", "a", "is_decimal_allowed", true, "min_value", 2, "max_value", 1)
    when "context-invalid-element" then typed("ContextBlock", "context", "elements", items(divider))
    when "input-invalid-element" then typed("InputBlock", "input", "label", plain("Label"), "element", button)
    when "block-id-too-long" then typed("DividerBlock", "divider", "block_id", repeated("x", 256))
    when "button-accessibility-label-too-long" then typed("Button", "button", "text", plain("A"), "action_id", "a", "accessibility_label", repeated("x", 76))
    when "workflow-button-text-too-long" then typed("WorkflowButtonElement", "workflow_button", "text", plain(repeated("x", 76)), "workflow", workflow, "action_id", "a")
    when "workflow-button-accessibility-label-too-long" then typed("WorkflowButtonElement", "workflow_button", "text", plain("Run"), "workflow", workflow, "action_id", "a", "accessibility_label", repeated("x", 76))
    when "alert-text-too-long" then typed("AlertBlock", "alert", "text", plain(repeated("x", 201)))
    when "card-title-too-long" then typed("CardBlock", "card", "title", plain(repeated("x", 151)))
    when "card-subtitle-too-long" then typed("CardBlock", "card", "title", plain("Card"), "subtitle", plain(repeated("x", 151)))
    when "card-body-too-long" then typed("CardBlock", "card", "body", plain(repeated("x", 201)))
    when "card-too-many-actions" then typed("CardBlock", "card", "title", plain("Card"), "actions", copies(4, ->(index) { button }))
    when "card-subtext-too-long" then typed("CardBlock", "card", "title", plain("Card"), "subtext", plain(repeated("x", 201)))
    when "carousel-empty" then typed("CarouselBlock", "carousel", "elements", items)
    when "carousel-too-many-cards" then typed("CarouselBlock", "carousel", "elements", copies(11, ->(index) { card }))
    when "container-title-too-long" then typed("ContainerBlock", "container", "title", plain(repeated("x", 151)), "child_blocks", items(divider))
    when "container-subtitle-too-long" then typed("ContainerBlock", "container", "title", plain("Container"), "subtitle", plain(repeated("x", 151)), "child_blocks", items(divider))
    when "container-too-many-child-blocks" then typed("ContainerBlock", "container", "title", plain("Container"), "child_blocks", copies(11, ->(index) { divider }))
    when "context-actions-too-many-elements" then typed("ContextActionsBlock", "context_actions", "elements", copies(6, ->(index) { icon_button }))
    when "feedback-button-text-too-long" then typed("FeedbackButtons", "feedback_buttons", "positive_button", feedback(repeated("x", 76), "good"), "negative_button", feedback("Bad", "bad"))
    when "feedback-button-value-too-long" then typed("FeedbackButtons", "feedback_buttons", "positive_button", feedback("Good", repeated("x", 2001)), "negative_button", feedback("Bad", "bad"))
    when "feedback-button-accessibility-label-too-long" then typed("FeedbackButtons", "feedback_buttons", "positive_button", map("text", plain("Good"), "value", "good", "accessibility_label", repeated("x", 76)), "negative_button", feedback("Bad", "bad"))
    when "icon-button-too-many-visible-users" then typed("IconButton", "icon_button", "text", plain("Delete"), "icon", "trash", "visible_to_user_ids", copies(11, ->(index) { "U" + index.to_s }))
    when "icon-button-value-too-long" then typed("IconButton", "icon_button", "text", plain("Delete"), "icon", "trash", "value", repeated("x", 2001))
    when "icon-button-accessibility-label-too-long" then typed("IconButton", "icon_button", "text", plain("Delete"), "icon", "trash", "accessibility_label", repeated("x", 76))
    when "data-table-too-few-rows" then data_table_case(items(items(raw_text("Name"))), "Names")
    when "data-table-too-many-rows" then data_table_case(copies(202, ->(index) { items(raw_text("A")) }), "Names")
    when "data-table-too-few-columns" then data_table_case(items(items, items), "Empty")
    when "data-table-too-many-columns" then data_table_case(copies(2, ->(row) { copies(21, ->(column) { raw_text("A") }) }), "Wide")
    when "data-table-page-size-too-small" then data_table_case(valid_rows, "Names", "page_size", 0)
    when "data-table-page-size-too-large" then data_table_case(valid_rows, "Names", "page_size", 101)
    when "data-table-cell-text-empty" then data_table_case(items(items(raw_text("Name")), items(raw_text(""))), "Names")
    when "table-layout-fallback-total-too-long" then invalid_case("Message", map("channel", "C123", "blocks", items(map("type", "layout", "label", "Table", "rows", items(map("items", items(map("block", map("type", "table", "rows", items(items(map("type", "raw_text", "text", repeated("😀", 5000))))))))), "fallback", items(map("type", "table", "rows", items(items(map("type", "raw_text", "text", repeated("😀", 5001))))))))))
    when "table-content-too-long" then typed("TableBlock", "table", "rows", items(items(obj("raw_number", "value", 1, "text", repeated("😀", 10001)))))
    when "table-total-content-too-long" then invalid_case("Message", map("channel", "C123", "blocks", items(obj("table", "rows", items(items(raw_text(repeated("😀", 5000))))), obj("table", "rows", items(items(obj("raw_number", "value", 1, "text", repeated("😀", 5001))))))))
    when "data-table-content-too-long" then data_table_case(items(items(raw_text("Name")), items(raw_text(repeated("x", 20000)))), "Names")
    when "home-seven-charts", "home-layout-seventh-chart"
      chart = obj("data_visualization", "title", "Chart", "chart", obj("pie", "segments", items(map("label", "A", "value", 1))))
      last = (id == "home-seven-charts") ? chart : obj("layout", "label", "Layout", "rows", items(map("items", items(map("block", chart)))))
      invalid_case("HomeTabView", map("type", "home", "blocks", [*Array.new(6, chart), last]))
    when "message-too-many-charts" then invalid_case("Message", {"channel" => "C123", "blocks" => Array.new(3) { obj("data_visualization", "title", "Chart", "chart", obj("pie", "segments", items(segment("A", 1)))) }})
    when "data-visualization-title-too-long" then typed("DataVisualizationBlock", "data_visualization", "title", repeated("x", 51), "chart", obj("pie", "segments", items(segment("A", 1))))
    when "pie-chart-empty" then typed("PieChart", "pie", "segments", items)
    when "pie-chart-too-many-segments" then typed("PieChart", "pie", "segments", copies(13, ->(index) { segment("S", 1) }))
    when "chart-segment-label-too-long" then typed("ChartSegment", "", "label", repeated("x", 21), "value", 1)
    when "chart-segment-value-not-positive" then typed("ChartSegment", "", "label", "A", "value", 0)
    when "chart-series-empty" then typed("LineChart", "line", "axis_config", axis("A"), "series", items)
    when "chart-duplicate-point-labels" then typed("LineChart", "line", "axis_config", axis("A", "B"), "series", items(series("Series", point("A", 1), point("A", 2))))
    when "chart-too-many-series" then typed("LineChart", "line", "series", copies(13, ->(index) { series("S" + index.to_s, point("A", 1)) }), "axis_config", axis("A"))
    when "data-series-name-too-long" then invalid_case("DataSeries", series(repeated("x", 21), point("A", 1)))
    when "data-series-empty" then invalid_case("DataSeries", map("name", "Series", "data", items))
    when "data-series-too-many-points" then invalid_case("DataSeries", series("Series", copies(21, ->(index) { point("P" + index.to_s, index) })))
    when "data-point-label-too-long" then invalid_case("DataPoint", point(repeated("x", 21), 1))
    when "axis-categories-empty" then invalid_case("AxisConfig", map("categories", items))
    when "axis-too-many-categories" then invalid_case("AxisConfig", map("categories", copies(21, ->(index) { "X" + index.to_s })))
    when "axis-category-label-too-long" then invalid_case("AxisConfig", axis(repeated("x", 21)))
    when "axis-label-too-long" then invalid_case("AxisConfig", map("categories", items("A"), "x_label", repeated("x", 51)))
    when "plain-text-input-min-length-negative" then typed("PlainTextInput", "plain_text_input", "action_id", "a", "min_length", limit("plain_text_input.min_length.min") - 1)
    when "plain-text-input-min-length-too-large" then typed("PlainTextInput", "plain_text_input", "action_id", "a", "min_length", limit("plain_text_input.min_length.max") + 1)
    when "plain-text-input-max-length-too-small" then typed("PlainTextInput", "plain_text_input", "action_id", "a", "max_length", limit("plain_text_input.max_length.min") - 1)
    when "rich-text-input-min-lines-too-small" then rich_text_input_case("min_lines", limit("rich_text_input.min_lines.min") - 1)
    when "rich-text-input-min-lines-too-large" then rich_text_input_case("min_lines", limit("rich_text_input.min_lines.max") + 1)
    when "rich-text-input-max-lines-too-small" then rich_text_input_case("max_lines", limit("rich_text_input.max_lines.min") - 1)
    when "rich-text-input-max-lines-too-large" then rich_text_input_case("max_lines", limit("rich_text_input.max_lines.max") + 1)
    when "multi-select-max-selected-items-too-small" then typed("UserMultiSelectElement", "multi_users_select", "action_id", "a", "max_selected_items", limit("multi_select.max_selected_items.min") - 1)
    when "conversation-filter-include-empty" then invalid_case("ConversationFilter", map("include", items))
    when "conversation-filter-unknown-include" then invalid_case("ConversationFilter", map("include", items("channel")))
    when "workflow-button-missing-action-id" then typed("WorkflowButtonElement", "workflow_button", "text", plain("Run"), "workflow", workflow)
    when "number-input-missing-decimal-flag" then typed("NumberInput", "number_input", "action_id", "a")
    when "slack-icon-missing-name" then typed("SlackIcon", "icon")
    when "slack-file-id-malformed" then invalid_case("SlackFile", map("id", "F0123456"))
    when "image-element-url-too-long" then typed("ImageElement", "image", "image_url", repeated("x", limit("image_element.image_url.max_length") + 1), "alt_text", "Alt")
    when "image-element-alt-text-too-long" then typed("ImageElement", "image", "image_url", "https://example.com/image.png", "alt_text", repeated("x", limit("image_element.alt_text.max_length") + 1))
    when "image-block-title-too-long" then typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "alt_text", "Alt", "title", plain(repeated("x", limit("image.title.max_length") + 1)))
    when "image-block-url-and-slack-file" then typed("ImageBlock", "image", "image_url", "https://example.com/image.png", "slack_file", map("id", "F0123ABC456"), "alt_text", "Alt")
    when "image-block-missing-source" then typed("ImageBlock", "image", "alt_text", "Alt")
    when "container-no-child-blocks" then typed("ContainerBlock", "container", "title", plain("Container"), "child_blocks", items)
    when "table-too-many-column-settings" then typed("TableBlock", "table", "rows", items(items(raw_text("A"))), "column_settings", copies(limit("table.column_settings.max_items") + 1, ->(index) {}))
    when "data-table-row-header-index-negative" then data_table_case(valid_rows, "Names", "row_header_column_index", limit("data_table.row_header_column_index.min") - 1)
    when "data-table-total-content-too-long" then two_data_tables_over_message_total
    when "markdown-total-too-long" then two_markdown_blocks_over_message_total
    when "plan-missing-tasks" then typed("PlanBlock", "plan", "title", "Plan")
    when "plan-too-many-tasks" then typed("PlanBlock", "plan", "title", "Plan", "tasks", copies(limit("plan.tasks.max_items") + 1, ->(index) { plan_task("task_" + index.to_s) }))
    when "plan-duplicate-task-ids" then typed("PlanBlock", "plan", "title", "Plan", "tasks", items(plan_task("task"), plan_task("task")))
    when "task-card-missing-status" then typed("TaskCardBlock", "task_card", "task_id", "task", "title", "Task")
    when "task-card-pending-status" then invalid_case("Message", map("channel", "C123", "blocks", items(obj("task_card", "task_id", "task", "title", "Task", "status", "pending"))))
    when "rich-text-list-indent-negative" then rich_text_list_case("indent", limit("rich_text_list.indent.min") - 1)
    when "rich-text-list-indent-too-large" then rich_text_list_case("indent", limit("rich_text_list.indent.max") + 1)
    when "rich-text-list-offset-negative" then rich_text_list_case("offset", limit("rich_text_list.offset.min") - 1)
    when "rich-text-list-border-negative" then rich_text_list_case("border", limit("rich_text_list.border.min") - 1)
    when "rich-text-list-border-too-large" then rich_text_list_case("border", limit("rich_text_list.border.max") + 1)
    when "rich-text-quote-border-negative" then rich_text_container("RichTextQuote", "rich_text_quote", limit("rich_text_quote.border.min") - 1)
    when "rich-text-quote-border-too-large" then rich_text_container("RichTextQuote", "rich_text_quote", limit("rich_text_quote.border.max") + 1)
    when "rich-text-preformatted-border-negative" then rich_text_container("RichTextCodeBlock", "rich_text_preformatted", limit("rich_text_preformatted.border.min") - 1)
    when "rich-text-preformatted-border-too-large" then rich_text_container("RichTextCodeBlock", "rich_text_preformatted", limit("rich_text_preformatted.border.max") + 1)
    when "video-thumbnail-url-too-long" then invalid_video("thumbnail_url", repeated("x", limit("video.thumbnail_url.max_length") + 1))
    when "video-url-too-long" then invalid_video("video_url", repeated("x", limit("video.video_url.max_length") + 1))
    when "video-title-url-too-long" then invalid_video("title_url", repeated("x", limit("video.title_url.max_length") + 1))
    when "video-provider-icon-url-too-long" then invalid_video("provider_icon_url", repeated("x", limit("video.provider_icon_url.max_length") + 1))
    when "view-external-id-too-long" then typed("HomeTab", "home", "blocks", items(divider), "external_id", repeated("x", limit("view.external_id.max_length") + 1))
    when "attachment-missing-blocks" then invalid_case("Attachment", map("fallback", "Summary"))
    else
      raise KeyError, "Unmapped invalid case: #{id}"
    end
  end

  def limit(path) = Slackblocks::Limits[path]
  def repeated(value, count) = value * count
  def copies(count, factory) = Array.new(count) { |index| factory.call(index) }
  def items(*values) = values
  def obj(type, *fields) = (type.empty? ? {} : {"type" => type}).merge(Hash[*fields])
  def map(*fields) = Hash[*fields]
  def invalid_case(name, value) = {"name" => name, "value" => value}
  def typed(name, type, *fields) = invalid_case(name, obj(type, *fields))
  def text_object(type, value) = obj(type, "text", value)
  def plain(value) = text_object("plain_text", value)
  def mrkdwn(value) = text_object("mrkdwn", value)

  def confirmation(title, text, confirm, deny) =
    invalid_case("Confirmation", map("title", plain(title), "text", mrkdwn(text), "confirm", plain(confirm), "deny", plain(deny)))

  def option(text, value) = map("text", plain(text), "value", value)
  def option_group_case(label, options) = invalid_case("OptionGroup", map("label", plain(label), "options", options))
  def feedback(text, value) = map("text", plain(text), "value", value)
  def button = obj("button", "text", plain("A"), "action_id", "a")
  def icon_button = obj("icon_button", "text", plain("Delete"), "icon", "trash")
  def workflow = map("trigger", map("url", "https://slack.com/shortcuts/Ft0/abc"))
  def input_element = obj("plain_text_input", "action_id", "a")
  def input_block = obj("input", "label", plain("Name"), "element", input_element)
  def divider = obj("divider")
  def card = obj("card", "title", plain("Card"))
  def raw_text(value) = obj("raw_text", "text", value)
  def valid_rows = items(items(raw_text("Name")), items(raw_text("Alice")))
  def segment(label, value) = map("label", label, "value", value)
  def point(label, value) = map("label", label, "value", value)

  def series(name, *points) =
    map("name", name, "data", ((points.length == 1 && points.first.is_a?(Array)) ? points.first : points))

  def axis(*categories) = map("categories", categories)
  def rich_text(value) = obj("text", "text", value)
  def plan_task(id) = map("task_id", id, "title", "Task", "status", "complete")

  def data_table_case(rows, caption, *fields) =
    invalid_case("DataTableBlock", obj("data_table", "rows", rows, "caption", caption, *fields))

  def valid_video =
    obj("video", "alt_text", "Video", "thumbnail_url", "https://example.com/thumbnail.png", "title", plain("Title"), "video_url", "https://example.com/video.mp4")

  def invalid_video(field, value) =
    invalid_case("VideoBlock", valid_video.merge(field => value))

  def rich_text_input_case(field, value) =
    typed("RichTextInputElement", "rich_text_input", "action_id", "a", field, value)

  def rich_text_list_case(field, value) =
    typed("RichTextList", "rich_text_list", "style", "bullet", "elements", items(obj("rich_text_section", "elements", items(rich_text("Item")))), field, value)

  def rich_text_container(name, type, border) =
    typed(name, type, "elements", items(rich_text("Text")), "border", border)

  def two_data_tables_over_message_total
    each = (limit("data_table.total_content.max_length") / 2) + 1
    table = obj("data_table", "rows", items(items(raw_text("Name")), items(raw_text(repeated("x", each - 4)))), "caption", "Names")
    invalid_case("Message", map("channel", "C123", "blocks", items(table, table)))
  end

  def two_markdown_blocks_over_message_total
    markdown = obj("markdown", "text", repeated("x", (limit("markdown.total_text.max_length") / 2) + 1))
    invalid_case("Message", map("channel", "C123", "blocks", items(markdown, markdown)))
  end
end
