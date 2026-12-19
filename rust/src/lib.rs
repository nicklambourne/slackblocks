#![doc = include_str!("../README.md")]
#![forbid(unsafe_code)]
#![warn(missing_docs, unreachable_pub)]

mod components;
mod decimal_bound;
mod error;
mod generated;
mod helpers;
mod number;
mod rules;
mod style;
mod text_input;
mod wire;

pub use components::{
    Accordion, AccordionSection, AccordionSectionBuilder, Paginator, PaginatorBuilder,
};
pub use error::{ErrorCategory, ValidationError};
pub use helpers::{AttachmentColor, BuilderPayload, block_kit_builder_url};
pub use number::JsonNumber;
pub use style::RichTextStyle;
pub use text_input::{PlainTextInput, TextInput};
// Explicit facade: independently audited; the model generator does not own this file.
pub use generated::{
    ActionsBlock, ActionsBlockBuilder, AlertBlock, AlertBlockBuilder, AlertLevel, AreaChart,
    AreaChartBuilder, Attachment, AttachmentBuilder, AuthProviderBlock, AuthProviderBlockBuilder,
    AuthProviderFallback, AxisConfig, AxisConfigBuilder, BarChart, BarChartBuilder, Block,
    ButtonElement, ButtonElementBuilder, ButtonStyle, CardBlock, CardBlockBuilder, CarouselBlock,
    CarouselBlockBuilder, ChannelMultiSelectElement, ChannelMultiSelectElementBuilder,
    ChannelSelectElement, ChannelSelectElementBuilder, Chart, ChartSegment, ChartSegmentBuilder,
    CheckboxesElement, CheckboxesElementBuilder, CitationDetails, ColumnAlign, ColumnSettings,
    ColumnSettingsBuilder, ConfirmationDialogue, ConfirmationDialogueBuilder, ContainerBlock,
    ContainerBlockBuilder, ContainerWidth, ContextActionsBlock, ContextActionsBlockBuilder,
    ContextActionsElement, ContextBlock, ContextBlockBuilder, ContextElement, ConversationFilter,
    ConversationFilterBuilder, ConversationMultiSelectElement,
    ConversationMultiSelectElementBuilder, ConversationSelectElement,
    ConversationSelectElementBuilder, DataPoint, DataPointBuilder, DataSeries, DataSeriesBuilder,
    DataTableBlock, DataTableBlockBuilder, DataTableCell, DataVisualizationBlock,
    DataVisualizationBlockBuilder, DatePickerElement, DatePickerElementBuilder,
    DateTimePickerElement, DateTimePickerElementBuilder, DispatchActionConfiguration,
    DispatchActionConfigurationBuilder, DividerBlock, DividerBlockBuilder, Element,
    EmailInputElement, EmailInputElementBuilder, ExternalCitationDetails,
    ExternalCitationDetailsBuilder, ExternalMultiSelectElement, ExternalMultiSelectElementBuilder,
    ExternalSelectElement, ExternalSelectElementBuilder, FeedbackButton, FeedbackButtonBuilder,
    FeedbackButtonsElement, FeedbackButtonsElementBuilder, FileBlock, FileBlockBuilder,
    FileCitationDetails, FileCitationDetailsBuilder, FileInputElement, FileInputElementBuilder,
    HeaderBlock, HeaderBlockBuilder, HomeTabView, HomeTabViewBuilder, IconButtonElement,
    IconButtonElementBuilder, IconButtonIcon, ImageBlock, ImageBlockBuilder, ImageElement,
    ImageElementBuilder, InputBlock, InputBlockBuilder, InputElement, InputParameter,
    InputParameterBuilder, LayoutAlignment, LayoutBlock, LayoutBlockBuilder, LayoutChild,
    LayoutFallback, LayoutGridLines, LayoutItem, LayoutItemBuilder, LayoutRow, LayoutRowBuilder,
    LayoutWidth, LineChart, LineChartBuilder, MarkdownBlock, MarkdownBlockBuilder, MarkdownText,
    MarkdownTextBuilder, MemoryCitationDetails, MemoryCitationDetailsBuilder,
    MessageCitationDetails, MessageCitationDetailsBuilder, MessagePayload, MessagePayloadBuilder,
    MessageResponse, MessageResponseBuilder, ModalView, ModalViewBuilder, NumberInputElement,
    NumberInputElementBuilder, OverflowElement, OverflowElementBuilder, PieChart, PieChartBuilder,
    PlainText, PlainTextBuilder, PlainTextInputElement, PlainTextInputElementBuilder, PlanBlock,
    PlanBlockBuilder, RadioButtonsElement, RadioButtonsElementBuilder, RawNumber, RawNumberBuilder,
    RawText, RawTextBuilder, ResponseType, RichTextBlock, RichTextBlockBuilder,
    RichTextBlockElement, RichTextCanvasMessageUnfurl, RichTextCanvasMessageUnfurlBuilder,
    RichTextChannel, RichTextChannelBuilder, RichTextCitation, RichTextCitationBuilder,
    RichTextCodeBlock, RichTextCodeBlockBuilder, RichTextColor, RichTextColorBuilder, RichTextDate,
    RichTextDateBuilder, RichTextEmoji, RichTextEmojiBuilder, RichTextFile, RichTextFileBuilder,
    RichTextInputElement, RichTextInputElementBuilder, RichTextLink, RichTextLinkBuilder,
    RichTextList, RichTextListBuilder, RichTextListStyle, RichTextQuote, RichTextQuoteBuilder,
    RichTextSection, RichTextSectionBuilder, RichTextSectionElement, RichTextText,
    RichTextTextBuilder, RichTextUser, RichTextUserBuilder, RichTextUserGroup,
    RichTextUserGroupBuilder, SectionBlock, SectionBlockBuilder, SelectOption, SelectOptionBuilder,
    SelectOptionGroup, SelectOptionGroupBuilder, SlackFile, SlackFileBuilder, SlackIcon,
    SlackIconBuilder, StaticMultiSelectElement, StaticMultiSelectElementBuilder,
    StaticSelectElement, StaticSelectElementBuilder, TableBlock, TableBlockBuilder, TableCell,
    TaskCardBlock, TaskCardBlockBuilder, TaskStatus, Text, TimePickerElement,
    TimePickerElementBuilder, Trigger, TriggerBuilder, UrlInputElement, UrlInputElementBuilder,
    UrlSource, UrlSourceBuilder, UserMultiSelectElement, UserMultiSelectElementBuilder,
    UserSelectElement, UserSelectElementBuilder, VideoBlock, VideoBlockBuilder, WebCitationDetails,
    WebCitationDetailsBuilder, WebhookMessage, WebhookMessageBuilder, Workflow, WorkflowBuilder,
    WorkflowButtonElement, WorkflowButtonElementBuilder,
};

/// The Cargo package version; independent of the shared specification version.
pub const VERSION: &str = env!("CARGO_PKG_VERSION");
/// Version of the shared Slack Block Kit contract.
pub const SPEC_VERSION: &str = generated::SPEC_VERSION;
