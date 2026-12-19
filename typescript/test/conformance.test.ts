import { readFileSync, readdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { describe, expect, it } from "vitest";

import limits from "../../spec/limits.json" with { type: "json" };

import * as api from "../src/index.js";
import {
  specVersion,
  actionsBlock,
  alertBlock,
  authProviderBlock,
  areaChart,
  axisConfig,
  barChart,
  cardBlock,
  carouselBlock,
  chartSegment,
  attachment,
  button,
  channelMultiSelect,
  channelSelect,
  checkboxes,
  columnSettings,
  confirmation,
  containerBlock,
  layoutBlock, layoutRow, layoutItem,
  contextBlock,
  contextActionsBlock,
  conversationFilter,
  conversationMultiSelect,
  conversationSelect,
  datePicker,
  dateTimePicker,
  dataPoint,
  dataSeries,
  dataTableBlock,
  dataVisualizationBlock,
  dispatchActionConfiguration,
  dividerBlock,
  emailInput,
  externalMultiSelect,
  externalSelect,
  feedbackButton,
  feedbackButtons,
  fileBlock,
  fileInput,
  headerBlock,
  homeTab,
  imageElement,
  imageBlock,
  iconButton,
  inputBlock,
  inputParameter,
  markdownBlock,
  message,
  messageResponse,
  modal,
  mrkdwn,
  numberInput,
  option,
  optionGroup,
  overflow,
  pieChart,
  planBlock,
  plainTextInput,
  radioButtons,
  rawNumber,
  rawText,
  richText,
  richTextBlock,
  richTextChannel,
  richTextCodeBlock,
  richTextEmoji,
  richTextDate,
  richTextColor,
  richTextFile,
  richTextCanvasMessageUnfurl,
  richTextInput,
  richTextLink,
  richTextList,
  richTextQuote,
  richTextSection,
  richTextUser,
  richTextUserGroup,
  sectionBlock,
  slackFile,
  slackIcon,
  staticMultiSelect,
  staticSelect,
  tableBlock,
  taskCardBlock,
  timePicker,
  trigger,
  type ErrorCategory,
  InvalidUsageError,
  plainText,
  urlInput,
  urlSource,
  userMultiSelect,
  userSelect,
  videoBlock,
  webhookMessage,
  workflow,
  workflowButton,
  lineChart,
} from "../src/index.js";

const PACKAGE_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SPEC_ROOT = resolve(PACKAGE_ROOT, "../spec");

interface ManifestFixture {
  id: string;
  slack_docs: string;
}

interface Manifest {
  spec_version: string;
  fixtures: ManifestFixture[];
}

interface Coverage {
  spec_version: string;
  capabilities: Record<string, string[]>;
}

interface InvalidManifest {
  spec_version: string;
  cases: Array<{ id: string; category: ErrorCategory; constraint: string }>;
}

function readJson<T>(path: string): T {
  return JSON.parse(readFileSync(path, "utf8")) as T;
}

function camelCase(key: string): string {
  return key.replace(/_([a-z])/g, (_, letter: string) => letter.toUpperCase());
}

function toCamel(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(toCamel);
  if (value !== null && typeof value === "object") {
    return Object.fromEntries(
      Object.entries(value).map(([key, nested]) => [camelCase(key), toCamel(nested)]),
    );
  }
  return value;
}

type FixtureInput = any;

function withoutType(input: FixtureInput): FixtureInput {
  const { type: _type, ...rest } = input;
  return rest;
}

function constructCard(payload: FixtureInput): unknown {
  const value = withoutType(payload);
  return cardBlock({
    ...value,
    heroImage: value.heroImage === undefined ? undefined : imageElement(withoutType(value.heroImage)),
    icon: value.icon === undefined ? undefined : imageElement(withoutType(value.icon)),
    actions: value.actions?.map((action: FixtureInput) => button(withoutType(action))),
    slackIcon:
      value.slackIcon === undefined ? undefined : slackIcon(value.slackIcon.name),
  });
}

function constructContextAction(payload: FixtureInput): unknown {
  const value = withoutType(payload);
  if (payload.type === "icon_button") return iconButton(value);
  if (payload.type === "feedback_buttons") {
    return feedbackButtons({
      ...value,
      positiveButton: feedbackButton(value.positiveButton),
      negativeButton: feedbackButton(value.negativeButton),
    });
  }
  throw new Error(`No context-action factory for ${String(payload.type)}`);
}

function constructChart(payload: FixtureInput): unknown {
  if (payload.type === "pie") {
    return pieChart(payload.segments.map((segment: FixtureInput) => chartSegment(segment)));
  }
  if (["area", "bar", "line"].includes(payload.type)) {
    const series =
      payload.series.map((series: FixtureInput) =>
        dataSeries({
          ...series,
          data: series.data.map((point: FixtureInput) => dataPoint(point)),
        }),
      );
    const axis = axisConfig(payload.axisConfig);
    if (payload.type === "area") return areaChart(series, axis);
    if (payload.type === "bar") return barChart(series, axis);
    return lineChart(series, axis);
  }
  throw new Error(`No chart factory for ${String(payload.type)}`);
}

function constructTask(payload: FixtureInput): unknown {
  const value = withoutType(payload);
  return taskCardBlock({
    ...value,
    details: value.details === undefined ? undefined : constructBlock(value.details),
    output: value.output === undefined ? undefined : constructBlock(value.output),
    sources: value.sources?.map((source: FixtureInput) => urlSource(withoutType(source))),
  });
}

function constructImage(value: FixtureInput): FixtureInput {
  return {
    ...value,
    slackFile: value.slackFile === undefined ? undefined : slackFile(value.slackFile),
  };
}

function constructBlock(payload: FixtureInput): unknown {
  const value = withoutType(payload);
  switch (payload.type) {
    case "actions": return actionsBlock(value);
    case "alert": return alertBlock(value);
    case "auth_provider": return authProviderBlock({...value, accessory: value.accessory === undefined ? undefined : overflow(withoutType(value.accessory)), fallback: value.fallback?.map((block: FixtureInput) => constructBlock(block))});
    case "card": return constructCard(payload);
    case "carousel":
      return carouselBlock({
        ...value,
        elements: value.elements.map((card: FixtureInput) => constructCard(card)),
      });
    case "layout":
      return layoutBlock({ ...value, rows: value.rows.map((row: FixtureInput) => layoutRow({ items: row.items.map((item: FixtureInput) => layoutItem({ ...item, block: constructBlock(item.block) })) })), fallback: value.fallback?.map((block: FixtureInput) => constructBlock(block)) });
    case "container":
      return containerBlock({
        ...value,
        childBlocks: value.childBlocks.map((block: FixtureInput) => constructBlock(block)),
      });
    case "context": return contextBlock(value);
    case "context_actions":
      return contextActionsBlock({
        ...value,
        elements: value.elements.map((element: FixtureInput) => constructContextAction(element)),
      });
    case "data_table":
      return dataTableBlock({
        ...value,
        rows: value.rows.map((row: FixtureInput[]) =>
          row.map((cell) =>
            cell.type === "raw_number"
              ? rawNumber(cell.value, cell.text)
              : rawText(cell.text),
          ),
        ),
      });
    case "data_visualization":
      return dataVisualizationBlock({ ...value, chart: constructChart(value.chart) });
    case "divider": return dividerBlock(value);
    case "file": return fileBlock(value);
    case "header": return headerBlock(value);
    case "image": return imageBlock(constructImage(value));
    case "input": return inputBlock(value);
    case "markdown": return markdownBlock(value);
    case "plan":
      return planBlock({
        ...value,
        tasks: value.tasks?.map((task: FixtureInput) => constructTask(task)),
      });
    case "rich_text": return richTextBlock(value);
    case "section": return sectionBlock(value);
    case "table": return tableBlock(value);
    case "task_card": return constructTask(payload);
    case "video": return videoBlock(value);
    default: throw new Error(`No block factory for ${String(payload.type)}`);
  }
}

function constructElement(input: FixtureInput): unknown {
  const value = withoutType(input);
  switch (input.type) {
    case "button": return button(value);
    case "channels_select": return channelSelect(value);
    case "checkboxes": return checkboxes(value);
    case "conversations_select": return conversationSelect(value);
    case "datepicker": return datePicker(value);
    case "datetimepicker": return dateTimePicker(value);
    case "email_text_input": return emailInput(value);
    case "feedback_buttons": return feedbackButtons(value);
    case "external_select": return externalSelect(value);
    case "image": return imageElement(constructImage(value));
    case "icon_button": return iconButton(value);
    case "multi_channels_select": return channelMultiSelect(value);
    case "multi_conversations_select": return conversationMultiSelect(value);
    case "multi_external_select": return externalMultiSelect(value);
    case "multi_static_select": return staticMultiSelect(value);
    case "multi_users_select": return userMultiSelect(value);
    case "number_input": return numberInput(value);
    case "overflow": return overflow(value);
    case "plain_text_input": return plainTextInput(value);
    case "radio_buttons": return radioButtons(value);
    case "rich_text_input":
      return richTextInput({
        ...value,
        initialValue:
          value.initialValue === undefined ? undefined : constructBlock(value.initialValue),
      });
    case "static_select": return staticSelect(value);
    case "timepicker": return timePicker(value);
    case "url_text_input": return urlInput(value);
    case "url": return urlSource(value);
    case "users_select": return userSelect(value);
    case "workflow_button": return workflowButton(value);
    default: throw new Error(`No element factory for ${String(input.type)}`);
  }
}

function constructObject(id: string, input: FixtureInput): unknown {
  switch (id) {
    case "confirmation_dialogue_basic": return confirmation(input);
    case "conversation_filter_basic": return conversationFilter(input);
    case "dispatch_action_configuration_basic": return dispatchActionConfiguration(input);
    case "input_parameter_basic": return inputParameter(input);
    case "option_basic":
    case "option_value_at_limit": return option(input);
    case "option_group_basic": return optionGroup(input);
    case "text_markdown_basic":
    case "text_markdown_verbatim": return mrkdwn(input.text, withoutType(input));
    case "text_plaintext_basic":
    case "text_plaintext_emoji": return plainText(input.text, withoutType(input));
    case "trigger_basic": return trigger(input);
    case "workflow_basic": return workflow(input);
    default: throw new Error(`No composition-object factory for ${id}`);
  }
}

function constructRichText(input: FixtureInput): unknown {
  const value = withoutType(input);
  switch (input.type) {
    case "channel": return richTextChannel(value.channelId, value.style, {}, value.tabId);
    case "emoji": return richTextEmoji(value.name, {}, value.skinTone, value.style);
    case "date": return richTextDate(value);
    case "color": return richTextColor(value);
    case "file": return richTextFile(value);
    case "canvas_message_unfurl": return richTextCanvasMessageUnfurl(value);
    case "rich_text": return richTextBlock(value);
    case "link": return richTextLink(value);
    case "rich_text_list": return richTextList(value);
    case "rich_text_preformatted": return richTextCodeBlock(value.elements, { border: value.border });
    case "rich_text_quote": return richTextQuote(value.elements, { border: value.border });
    case "rich_text_section": return richTextSection(value.elements);
    case "text": return richText(value.text, value.style);
    case "user": return richTextUser(value.userId, value.style);
    case "usergroup": return richTextUserGroup(value.usergroupId, value.style);
    default: throw new Error(`No rich-text factory for ${String(input.type)}`);
  }
}

function constructFixture(id: string, expected: FixtureInput): unknown {
  if (id === "elements/button_enabled") return api.Button().text("Approve").disabled(false).build();
  if (id === "elements/button_disabled") return api.Button().text("Approve").disabled(true).build();
  if (id === "elements/button_disabled_reason") return api.Button().text("Approve").disabled(true).disabledReason("Pending").build();
  if (id === "elements/button_disabled_at_limit") return api.Button().text("Approve").disabled(true).disabledReason("😀".repeat(150)).build();
  if (id === "elements/select_search_false") return api.StaticSelect().options(api.option({text: "A", value: "a"})).showSearchInput(false).build();
  if (id === "elements/select_search_true") return api.StaticSelect().options(api.option({text: "A", value: "a"})).showSearchInput(true).build();
  if (id === "blocks/plan_task_sources") return api.PlanBlock().title("Plan").tasks(api.TaskCardBlock().taskId("read").title("Read").status("complete").icon(api.slackIcon("book")).hideTitle(true).sources(api.urlSource({ url: "https://docs.slack.dev/", text: "Docs" }))).blockId("plan").build();
  if (id === "blocks/task_icon") return api.TaskCardBlock().taskId("read").title("Read").status("complete").icon(api.slackIcon("book")).hideTitle(false).sources(api.urlSource({ url: "https://docs.slack.dev/", text: "Docs" })).blockId("task").build();
  if (id === "rich_text/text_content_style") return api.RichText().text("Sample").style({ underline: true, highlight: true, clientHighlight: false, unlink: false, code: false }).build();
  if (id === "rich_text/link_content_style") return api.RichTextLink().url("https://example.com").style({ underline: true, highlight: true, clientHighlight: false, unlink: false, code: false }).build();
  if (id === "rich_text/citation_file_minimal") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "file", fileId: "F12345678"}).build();
  if (id === "rich_text/citation_file_full") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "file", fileId: "F12345678", descriptor: "Brief"}).index(0).fromLlm(false).isSlackUrl(false).build();
  if (id === "rich_text/citation_external_minimal") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "external", appName: "Docs", appIconUrl: "https://example.com/icon.png"}).build();
  if (id === "rich_text/citation_external_full") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "external", appName: "Docs", appIconUrl: "https://example.com/icon.png"}).index(1).fromLlm(false).isSlackUrl(false).build();
  if (id === "rich_text/citation_web_minimal") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "web", displayName: "Slack"}).build();
  if (id === "rich_text/citation_web_full") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "web", displayName: "Slack", title: "Guide", snippet: "Read the guide"}).index(1.5).fromLlm(false).isSlackUrl(false).build();
  if (id === "rich_text/citation_message_minimal") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "message", channel: "C12345678", messageTs: "1701000042.010000"}).build();
  if (id === "rich_text/citation_message_full") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "message", channel: "C12345678", messageTs: "1701000042.010000"}).index(-1).fromLlm(false).isSlackUrl(true).build();
  if (id === "rich_text/citation_memory_minimal") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "memory", memoryId: "M12345678"}).build();
  if (id === "rich_text/citation_memory_full") return api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "memory", memoryId: "M12345678"}).index(2).fromLlm(false).isSlackUrl(false).build();
  if (id === "blocks/alert_plain_text_limit") return api.alertBlock({text: api.plainText("😀".repeat(200)), level: "info", blockId: "a".repeat(255)});
  if (id === "elements/button_agent_prompt") return api.Button().text("Summarize").agentPrompt("Summarize this incident.").build();
  if (id === "elements/button_agent_prompt_display") return api.Button().text("Summarize").actionId("summarize").agentPrompt("Summarize this incident.").agentPromptDisplay("x".repeat(80)).build();
  if (id === "elements/button_agent_prompt_at_limit") return api.Button().text("Summarize").agentPrompt("😀".repeat(4000)).build();
  if (id === "elements/button_agent_prompt_empty") return api.Button().text("Summarize").agentPrompt("").agentPromptDisplay("").build();
  const [category, name] = id.split("/") as [string, string];
  const input = toCamel(expected) as FixtureInput;
  switch (category) {
    case "attachments": return attachment(input);
    case "blocks": return constructBlock(input);
    case "elements": return name === "file_input_basic" ? fileInput(input) : constructElement(input);
    case "messages":
      if (name === "message_response") return messageResponse(input);
      return name.startsWith("webhook_") ? webhookMessage(input) : message(input);
    case "objects": return constructObject(name, input);
    case "rich_text": return constructRichText(input);
    case "views": return input.type === "modal" ? modal(withoutType(input)) : homeTab(withoutType(input));
    default: throw new Error(`Unknown fixture category ${category}`);
  }
}

const manifest = readJson<Manifest>(resolve(SPEC_ROOT, "manifest.json"));
const packageJson = readJson<{ slackblocksSpecVersion: string }>(
  resolve(dirname(fileURLToPath(import.meta.url)), "../package.json"),
);
const coverage = readJson<Coverage>(resolve(SPEC_ROOT, "coverage.json"));

function scalarPaths(value: unknown, prefix: string[] = []): string[] {
  if (value === null || typeof value !== "object" || Array.isArray(value)) {
    return [prefix.join(".")];
  }
  return Object.entries(value).flatMap(([key, nested]) =>
    scalarPaths(nested, [...prefix, key]),
  );
}

describe("valid conformance corpus", () => {
  it("declares the current spec and a non-empty fixture corpus", () => {
    expect(manifest.spec_version).toBe(specVersion);
    expect(packageJson.slackblocksSpecVersion).toBe(specVersion);
    expect(manifest.fixtures.length).toBeGreaterThan(0);
    expect(new Set(manifest.fixtures.map(({ id }) => id)).size).toBe(
      manifest.fixtures.length,
    );
  });

  it("covers every declared shared JSON capability with an official fixture", () => {
    expect(coverage.spec_version).toBe(manifest.spec_version);
    const fixtures = new Map(manifest.fixtures.map((fixture) => [fixture.id, fixture]));
    for (const [capability, fixtureIds] of Object.entries(coverage.capabilities)) {
      expect(fixtureIds.length, capability).toBeGreaterThan(0);
      for (const fixtureId of fixtureIds) {
        const fixture = fixtures.get(fixtureId);
        expect(fixture, `${capability} -> ${fixtureId}`).toBeDefined();
        expect(fixture?.slack_docs).toMatch(/^https:\/\/docs\.slack\.dev\//);
      }
    }
  });

  for (const fixture of manifest.fixtures) {
    it(fixture.id, () => {
      const expected = readJson<Record<string, unknown>>(
        resolve(SPEC_ROOT, "fixtures/valid", `${fixture.id}.json`),
      );
      expect(constructFixture(fixture.id, expected)).toEqual(expected);
    });
  }

  it("has an empty TypeScript skip list", () => {
    const entries = readFileSync(resolve(PACKAGE_ROOT, "conformance/skiplist.txt"), "utf8")
      .split("\n")
      .filter((line) => line !== "" && !line.startsWith("#"));
    expect(entries).toEqual([]);
  });

  it("contains no undeclared fixture files", () => {
    const ids = new Set(manifest.fixtures.map(({ id }) => id));
    const categories = readdirSync(resolve(SPEC_ROOT, "fixtures/valid"));
    const files = categories.flatMap((category) =>
      readdirSync(resolve(SPEC_ROOT, "fixtures/valid", category)).map(
        (file) => `${category}/${file.replace(/\.json$/, "")}`,
      ),
    );
    expect(new Set(files)).toEqual(ids);
  });
});

const choice = () => option({ text: "A", value: "a" });
const video = (overrides: Record<string, unknown> = {}) =>
  videoBlock({
    altText: "Video",
    thumbnailUrl: "https://example.com/thumbnail.png",
    title: "Title",
    videoUrl: "https://example.com/video.mp4",
    ...overrides,
  });
const validCard = () => cardBlock({ title: "Card" });
const validFeedbackButton = () => feedbackButton({ text: "Good", value: "good" });
const validTableRows = () => [
  [rawText("Name")],
  [rawText("Alice")],
];
const validAxis = () => axisConfig({ categories: ["A"] });
const validSeries = (name = "Series") =>
  dataSeries({ name, data: [dataPoint({ label: "A", value: 1 })] });
const validWorkflow = () =>
  workflow({ trigger: trigger({ url: "https://slack.com/shortcuts/Ft0/abc" }) });
const validTask = (taskId = "task") =>
  taskCardBlock({ taskId, title: "Task", status: "complete" });
const listItem = () => richTextSection([richText("Item")]);
const validImageUrl = "https://example.com/image.png";

const invalidCases: Record<string, () => unknown> = {
  "raw-number-empty-text": () => rawNumber(0, ""),
  "layout-message-budget": () => message({channel: "C123", blocks: Array.from({length:51}, () => layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]})]}))}),
  "layout-view-budget": () => homeTab({blocks: Array.from({length:101}, () => layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]})]}))}),
  "layout-label-empty": () => layoutBlock({label: "", rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]})]}),
  "layout-label-too-long": () => layoutBlock({label: "😀".repeat(151), rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]})]}),
  "layout-rows-empty": () => layoutBlock({label: "Layout", rows: []}),
  "layout-too-many-rows": () => layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]}), layoutRow({items: [layoutItem({block: dividerBlock({})})]}), layoutRow({items: [layoutItem({block: dividerBlock({})})]}), layoutRow({items: [layoutItem({block: dividerBlock({})})]}), layoutRow({items: [layoutItem({block: dividerBlock({})})]}), layoutRow({items: [layoutItem({block: dividerBlock({})})]})]}),
  "layout-items-empty": () => layoutRow({items: []}),
  "layout-too-many-items": () => layoutRow({items: [layoutItem({block: dividerBlock({})}), layoutItem({block: dividerBlock({})}), layoutItem({block: dividerBlock({})}), layoutItem({block: dividerBlock({})})]}),
  "layout-markdown-child": () => layoutItem({block: markdownBlock({text:"No"}) as FixtureInput}),
  "layout-direct-child": () => layoutItem({block: layoutBlock({label:"Nested",rows:[layoutRow({items:[layoutItem({block:dividerBlock()})]})]}) as FixtureInput}),
  "layout-fallback-actions": () => layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dividerBlock()})]})], fallback: [actionsBlock({elements:[button({text:"Go"})]})] as FixtureInput}),
  "layout-wide-siblings": () => layoutRow({items: [layoutItem({block: carouselBlock({elements: [cardBlock({title: plainText("Card")})]})}), layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})})]}),
  "layout-chart-half": () => layoutRow({items: [layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})}), layoutItem({block: dividerBlock({})})]}),
  "layout-depth-three": () => layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: containerBlock({title: "Container", childBlocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dividerBlock({})})]})]})]})})]})]}),
  "layout-message-alert": () => message({channel: "C123", blocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: alertBlock({text: plainText("Modal only")})})]})]})]}),
  "layout-modal-input-submit": () => modal({title: plainText("Input"), blocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: inputBlock({label: plainText("Name"), element: plainTextInput({actionId: "name"})})})]})]})]}),
  "layout-three-charts": () => message({channel: "C123", blocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})})]}), layoutRow({items: [layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})})]}), layoutRow({items: [layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})})]})]})]}),
  "layout-chart-three-items": () => layoutRow({items: [layoutItem({block: dividerBlock({})}), layoutItem({block: dataVisualizationBlock({title: "Chart", chart: pieChart([chartSegment({label: "One", value: 1})])})}), layoutItem({block: dividerBlock({})})]}),
  "layout-nested-table-total": () => message({channel: "C123", blocks: [containerBlock({title: plainText("Group"), childBlocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dataTableBlock({rows: [[rawText("H")], [rawText("xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")]], caption: "Data"})})]})]}), layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: dataTableBlock({rows: [[rawText("H")], [rawText("xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")]], caption: "Data"})})]})]})]})]}),
  "home-invalid-block-surface": () => homeTab({blocks: [fileBlock({externalId: "synthetic", source: "remote"})]}),
  "modal-invalid-block-surface": () => modal({title: plainText("Surface updates"), blocks: [fileBlock({externalId: "synthetic", source: "remote"})]}),
  "layout-home-file": () => homeTab({blocks: [layoutBlock({label: "Layout", rows: [layoutRow({items: [layoutItem({block: fileBlock({externalId: "synthetic", source: "remote"})})]})], blockId: "layout"})]}),
  "home-markdown-total-too-long": () => homeTab({blocks: [markdownBlock({text: "😀".repeat(6000), blockId: "first"}), markdownBlock({text: "😀".repeat(6001), blockId: "second"})]}),
  "modal-markdown-total-too-long": () => modal({title: plainText("Surface updates"), blocks: [markdownBlock({text: "😀".repeat(6000), blockId: "first"}), markdownBlock({text: "😀".repeat(6001), blockId: "second"})]}),
  "channel-tab-id-empty": () => richTextChannel("C0261C65XNY", undefined, {}, ""),
  "auth-provider-value-empty": () => authProviderBlock({value: "", name: plainText("GitHub"), isConnected: false}),
  "auth-provider-value-too-long": () => authProviderBlock({value: "😀".repeat(151), name: plainText("GitHub"), isConnected: false}),
  "auth-provider-name-empty": () => authProviderBlock({value: "github", name: plainText(""), isConnected: false}),
  "auth-provider-name-too-long": () => authProviderBlock({value: "github", name: plainText("😀".repeat(76)), isConnected: false}),
  "auth-provider-description-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, description: plainText("")}),
  "auth-provider-description-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, description: plainText("😀".repeat(151))}),
  "auth-provider-connected-identity-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, connectedIdentity: plainText("")}),
  "auth-provider-connected-identity-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, connectedIdentity: plainText("😀".repeat(76))}),
  "auth-provider-connected-context-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, connectedContext: plainText("")}),
  "auth-provider-connected-context-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, connectedContext: plainText("😀".repeat(76))}),
  "auth-provider-icon-url-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: ""}),
  "auth-provider-icon-url-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}),
  "auth-provider-icon-url-http": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "http://example.com/connect"}),
  "auth-provider-icon-url-userinfo": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "https://user@example.com"}),
  "auth-provider-icon-url-control": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "https://example.com/\n"}),
  "auth-provider-icon-url-no-host": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "https:///connect"}),
  "auth-provider-auth-url-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: ""}),
  "auth-provider-auth-url-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}),
  "auth-provider-auth-url-http": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "http://example.com/connect"}),
  "auth-provider-auth-url-userinfo": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "https://user@example.com"}),
  "auth-provider-auth-url-control": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "https://example.com/\n"}),
  "auth-provider-auth-url-no-host": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "https:///connect"}),
  "auth-provider-disconnect-url-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: ""}),
  "auth-provider-disconnect-url-too-long": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: "https://example.com/xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"}),
  "auth-provider-disconnect-url-http": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: "http://example.com/connect"}),
  "auth-provider-disconnect-url-userinfo": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: "https://user@example.com"}),
  "auth-provider-disconnect-url-control": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: "https://example.com/\n"}),
  "auth-provider-disconnect-url-no-host": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, disconnectUrl: "https:///connect"}),
  "auth-provider-icon-loopback": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, iconUrl: "http://localhost/icon"}),
  "auth-provider-localhost-prefix": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, authUrl: "http://localhost.evil.example/"}),
  "auth-provider-fallback-empty": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, fallback: []}),
  "auth-provider-reserved-connect": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, accessory: overflow({actionId: "auth_provider_connect", options: [option({text: plainText("Account"), value: "account"}), option({text: plainText("Settings"), value: "settings"})]})}),
  "auth-provider-reserved-disconnect": () => authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false, accessory: overflow({actionId: "auth_provider_disconnect", options: [option({text: plainText("Account"), value: "account"}), option({text: plainText("Settings"), value: "settings"})]})}),
  "auth-provider-message-surface": () => message({channel: "C123", blocks: [authProviderBlock({value: "github", name: plainText("GitHub"), isConnected: false})]}),
  "rich-text-date-format-empty": () => richTextDate({timestamp: 0, format: ""}),
  "rich-text-date-timezone-empty": () => richTextDate({timestamp: 0, format: "{date_short}", timezone: ""}),
  "rich-text-date-url-empty": () => richTextDate({timestamp: 0, format: "{date_short}", url: ""}),
  "rich-text-date-fallback-empty": () => richTextDate({timestamp: 0, format: "{date_short}", fallback: ""}),
  "rich-text-date-preformatted": () => richTextCodeBlock([richTextDate({timestamp: 0, format: "{date_short}"})]),
  "rich-text-color-value-empty": () => richTextColor({value: ""}),
  "rich-text-color-preformatted": () => richTextCodeBlock([richTextColor({value: "#aBc"})]),
  "rich-text-file-file-id-empty": () => richTextFile({fileId: ""}),
  "rich-text-file-preformatted": () => richTextCodeBlock([richTextFile({fileId: "F12345678"})]),
  "rich-text-canvas-message-unfurl-root-message-ts-empty": () => richTextCanvasMessageUnfurl({rootMessageTs: "", rootMessageChannel: "C12345678"}),
  "rich-text-canvas-message-unfurl-root-message-channel-empty": () => richTextCanvasMessageUnfurl({rootMessageTs: "1797026400.123456", rootMessageChannel: ""}),
  "rich-text-canvas-message-unfurl-preformatted": () => richTextCodeBlock([richTextCanvasMessageUnfurl({rootMessageTs: "1797026400.123456", rootMessageChannel: "C12345678"})]),
  "rich-text-file-text-empty": () => richTextFile({fileId: "F12345678", text: ""}),
  "rich-text-citation-file-id-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "file", fileId: "", descriptor: "Brief"}).build(),
  "rich-text-citation-descriptor-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "file", fileId: "F12345678", descriptor: ""}).build(),
  "rich-text-citation-app-name-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "external", appName: "", appIconUrl: "https://example.com/icon.png"}).build(),
  "rich-text-citation-app-icon-url-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "external", appName: "Docs", appIconUrl: ""}).build(),
  "rich-text-citation-display-name-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "web", displayName: "", title: "Guide", snippet: "Read the guide"}).build(),
  "rich-text-citation-title-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "web", displayName: "Slack", title: "", snippet: "Read the guide"}).build(),
  "rich-text-citation-snippet-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "web", displayName: "Slack", title: "Guide", snippet: ""}).build(),
  "rich-text-citation-url-empty": () => api.RichTextCitation().url("").text("Developer documentation").details({citationType: "web", displayName: "Slack", title: "Guide", snippet: "Read the guide"}).build(),
  "rich-text-citation-text-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("").details({citationType: "web", displayName: "Slack", title: "Guide", snippet: "Read the guide"}).build(),
  "rich-text-citation-channel-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "message", channel: "", messageTs: "1701000042.010000"}).build(),
  "rich-text-citation-message-ts-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "message", channel: "C12345678", messageTs: ""}).build(),
  "rich-text-citation-memory-id-empty": () => api.RichTextCitation().url("https://docs.slack.dev/").text("Developer documentation").details({citationType: "memory", memoryId: ""}).build(),
  "rich-text-file-url-empty": () => richTextFile({fileId: "F12345678", url: ""}),
  "text-empty": () => plainText(""),
  "text-too-long": () => plainText("x".repeat(3001)),
  "disabled-reason-missing-flag": () => api.Button().text("Approve").disabledReason("Pending").build(),
  "disabled-reason-false": () => api.Button().text("Approve").disabled(false).disabledReason("Pending").build(),
  "disabled-reason-too-long": () => api.Button().text("Approve").disabled(true).disabledReason("😀".repeat(151)).build(),
  "button-agent-prompt-too-long": () => api.Button().text("A").agentPrompt("😀".repeat(4001)).build(),
  "button-agent-prompt-display-without-prompt": () => api.Button().text("A").agentPromptDisplay("").build(),
  "button-action-id-too-long": () =>
    button({ text: "A", actionId: "x".repeat(limits.action_id.max_length + 1) }),
  "button-text-too-long": () =>
    button({ text: "x".repeat(limits.button.text.max_length + 1), actionId: "a" }),
  "button-url-too-long": () =>
    button({ text: "A", actionId: "a", url: "x".repeat(limits.button.url.max_length + 1) }),
  "button-value-too-long": () =>
    button({
      text: "A",
      actionId: "a",
      value: "x".repeat(limits.button.value.max_length + 1),
    }),
  "confirmation-title-too-long": () =>
    confirmation({
      title: "x".repeat(limits.confirmation.title.max_length + 1),
      text: "Text",
      confirm: "Yes",
      deny: "No",
    }),
  "confirmation-text-too-long": () =>
    confirmation({
      title: "Title",
      text: "x".repeat(limits.confirmation.text.max_length + 1),
      confirm: "Yes",
      deny: "No",
    }),
  "confirmation-confirm-too-long": () =>
    confirmation({
      title: "Title",
      text: "Text",
      confirm: "x".repeat(limits.confirmation.confirm.max_length + 1),
      deny: "No",
    }),
  "confirmation-deny-too-long": () =>
    confirmation({
      title: "Title",
      text: "Text",
      confirm: "Yes",
      deny: "x".repeat(limits.confirmation.deny.max_length + 1),
    }),
  "option-text-too-long": () =>
    option({ text: "x".repeat(limits.option.text.max_length + 1), value: "a" }),
  "option-value-too-long": () =>
    option({ text: "A", value: "x".repeat(limits.option.value.max_length + 1) }),
  "option-description-too-long": () =>
    option({
      text: "A",
      value: "a",
      description: "x".repeat(limits.option.description.max_length + 1),
    }),
  "option-group-label-too-long": () =>
    optionGroup({
      label: "x".repeat(limits.option_group.label.max_length + 1),
      options: [choice()],
    }),
  "option-group-empty": () => optionGroup({ label: "Group", options: [] }),
  "option-group-too-many-options": () =>
    optionGroup({
      label: "Group",
      options: Array.from({ length: limits.option_group.options.max_items + 1 }, choice),
    }),
  "select-placeholder-too-long": () =>
    staticSelect({
      actionId: "a",
      options: [choice()],
      placeholder: "x".repeat(limits.select.placeholder.max_length + 1),
    }),
  "plain-text-input-placeholder-too-long": () =>
    plainTextInput({
      actionId: "a",
      placeholder: "x".repeat(limits.plain_text_input.placeholder.max_length + 1),
    }),
  "email-input-placeholder-too-long": () =>
    emailInput({
      actionId: "a",
      placeholder: "x".repeat(limits.email_input.placeholder.max_length + 1),
    }),
  "url-input-placeholder-too-long": () =>
    urlInput({
      actionId: "a",
      placeholder: "x".repeat(limits.url_input.placeholder.max_length + 1),
    }),
  "number-input-placeholder-too-long": () =>
    numberInput({
      actionId: "a",
      isDecimalAllowed: false,
      placeholder: "x".repeat(limits.number_input.placeholder.max_length + 1),
    }),
  "date-picker-placeholder-too-long": () =>
    datePicker({
      actionId: "a",
      placeholder: "x".repeat(limits.date_picker.placeholder.max_length + 1),
    }),
  "time-picker-placeholder-too-long": () =>
    timePicker({
      actionId: "a",
      placeholder: "x".repeat(limits.time_picker.placeholder.max_length + 1),
    }),
  "rich-text-input-placeholder-too-long": () =>
    richTextInput({
      actionId: "a",
      placeholder: "x".repeat(limits.rich_text_input.placeholder.max_length + 1),
    }),
  "select-too-many-options": () =>
    staticSelect({
      actionId: "a",
      options: Array.from({ length: limits.select.options.max_items + 1 }, choice),
    }),
  "select-too-many-option-groups": () =>
    staticSelect({
      actionId: "a",
      optionGroups: Array.from(
        { length: limits.select.option_groups.max_items + 1 },
        () => optionGroup({ label: "Group", options: [choice()] }),
      ),
    }),
  "overflow-empty": () => overflow({ actionId: "a", options: [] }),
  "overflow-too-many-options": () =>
    overflow({
      actionId: "a",
      options: Array.from({ length: limits.overflow.options.max_items + 1 }, choice),
    }),
  "checkboxes-empty": () => checkboxes({ actionId: "a", options: [] }),
  "checkboxes-too-many-options": () =>
    checkboxes({
      actionId: "a",
      options: Array.from({ length: limits.checkboxes.options.max_items + 1 }, choice),
    }),
  "radio-buttons-empty": () => radioButtons({ actionId: "a", options: [] }),
  "radio-buttons-too-many-options": () =>
    radioButtons({
      actionId: "a",
      options: Array.from({ length: limits.radio_buttons.options.max_items + 1 }, choice),
    }),
  // Astral-plane emoji pin that the limit counts Unicode code points.
  "option-url-too-long": () =>
    option({
      text: "A",
      value: "a",
      url: "\u{1F642}".repeat(limits.option.url.max_length + 1),
    }),
  "table-too-many-rows": () =>
    tableBlock({
      rows: Array.from({ length: limits.table.rows.max_items + 1 }, () => [rawText("A")]),
    }),
  "table-too-many-columns": () =>
    tableBlock({
      rows: [Array.from({ length: limits.table.columns.max_items + 1 }, () => rawText("A"))],
    }),
  "file-input-max-files-too-small": () =>
    fileInput({ actionId: "a", maxFiles: limits.file_input.max_files.min - 1 }),
  "file-input-max-files-too-large": () =>
    fileInput({ actionId: "a", maxFiles: limits.file_input.max_files.max + 1 }),
  "dispatch-action-no-triggers": () => dispatchActionConfiguration({ triggerActionsOn: [] }),
  "dispatch-action-missing-triggers": () => dispatchActionConfiguration({} as any),
  "dispatch-action-too-many-triggers": () =>
    dispatchActionConfiguration({
      triggerActionsOn: ["on_enter_pressed", "on_character_entered", "on_enter_pressed"],
    }),
  "plain-text-input-max-length-too-large": () =>
    plainTextInput({
      actionId: "a",
      maxLength: limits.plain_text_input.max_length.max + 1,
    }),
  "actions-too-many-elements": () =>
    actionsBlock({
      elements: Array.from({ length: limits.actions.elements.max_items + 1 }, () =>
        button({ text: "A", actionId: "a" }),
      ),
    }),
  "context-too-many-elements": () =>
    contextBlock({
      elements: Array.from(
        { length: limits.context.elements.max_items + 1 },
        () => mrkdwn("A"),
      ),
    }),
  "header-text-too-long": () =>
    headerBlock({ text: "x".repeat(limits.header.text.max_length + 1) }),
  "image-url-too-long": () =>
    imageBlock({ imageUrl: "x".repeat(limits.image.image_url.max_length + 1), altText: "Alt" }),
  "image-alt-text-too-long": () =>
    imageBlock({
      imageUrl: "https://example.com/image.png",
      altText: "x".repeat(limits.image.alt_text.max_length + 1),
    }),
  "input-label-too-long": () =>
    inputBlock({
      label: "x".repeat(limits.input.label.max_length + 1),
      element: plainTextInput({ actionId: "a" }),
    }),
  "input-hint-too-long": () =>
    inputBlock({
      label: "Label",
      hint: "x".repeat(limits.input.hint.max_length + 1),
      element: plainTextInput({ actionId: "a" }),
    }),
  "markdown-too-long": () =>
    markdownBlock({ text: "x".repeat(limits.markdown.text.max_length + 1) }),
  "section-text-too-long": () =>
    sectionBlock({ text: "x".repeat(limits.section.text.max_length + 1) }),
  "section-too-many-fields": () =>
    sectionBlock({ fields: Array(limits.section.fields.max_items + 1).fill("x") }),
  "section-field-too-long": () =>
    sectionBlock({ fields: ["x".repeat(limits.section.fields.item_max_length + 1)] }),
  "video-alt-text-too-long": () =>
    video({ altText: "x".repeat(limits.video.alt_text.max_length + 1) }),
  "video-title-too-long": () =>
    video({ title: "x".repeat(limits.video.title.max_length + 1) }),
  "video-author-name-too-long": () =>
    video({ authorName: "x".repeat(limits.video.author_name.max_length + 1) }),
  "video-description-too-long": () =>
    video({ description: "x".repeat(limits.video.description.max_length + 1) }),
  "video-provider-name-too-long": () =>
    video({ providerName: "x".repeat(limits.video.provider_name.max_length + 1) }),
  "message-channel-empty": () => message({ channel: "" }),
  "message-too-many-blocks": () =>
    message({
      channel: "C123",
      blocks: Array.from(
        { length: limits.message.blocks.max_items + 1 },
        () => dividerBlock(),
      ),
    }),
  "message-too-many-attachments": () =>
    message({
      channel: "C123",
      attachments: Array.from(
        { length: limits.message.attachments.max_items + 1 },
        () => attachment({ blocks: [dividerBlock()] }),
      ),
    }),
  "message-invalid-block-surface": () =>
    message({ channel: "C123", blocks: [alertBlock({ text: "Modal only" })] }),
  "modal-input-requires-submit": () =>
    modal({
      title: "Missing submit",
      blocks: [
        inputBlock({
          label: "Name",
          element: plainTextInput({ actionId: "name" }),
        }),
      ],
    }),
  "view-too-many-blocks": () =>
    homeTab({
      blocks: Array.from({ length: limits.view.blocks.max_items + 1 }, () => dividerBlock()),
    }),
  "view-private-metadata-too-long": () =>
    homeTab({
      blocks: [dividerBlock()],
      privateMetadata: "x".repeat(limits.view.private_metadata.max_length + 1),
    }),
  "view-callback-id-too-long": () =>
    homeTab({
      blocks: [dividerBlock()],
      callbackId: "x".repeat(limits.view.callback_id.max_length + 1),
    }),
  "view-title-too-long": () =>
    modal({
      title: "x".repeat(limits.view.title.max_length + 1),
      blocks: [dividerBlock()],
    }),
  "view-close-too-long": () =>
    modal({
      title: "Title",
      close: "x".repeat(limits.view.close.max_length + 1),
      blocks: [dividerBlock()],
    }),
  "view-submit-too-long": () =>
    modal({
      title: "Title",
      submit: "x".repeat(limits.view.submit.max_length + 1),
      blocks: [dividerBlock()],
    }),
  "section-missing-content": () => sectionBlock({}),
  "section-empty-fields": () => sectionBlock({ fields: [] }),
  "static-select-options-and-groups": () =>
    staticSelect({ actionId: "a", options: [choice()], optionGroups: [{ label: plainText("A") }] }),
  "image-url-and-slack-file": () =>
    imageElement({
      altText: "image",
      imageUrl: "https://example.com/image.png",
      slackFile: slackFile({ id: "F0123ABC456" }),
    } as any),
  "number-bound-inverted-large-integer": () => numberInput({isDecimalAllowed:true,minValue:"9007199254740993",maxValue:"9007199254740992"}),
  "number-bound-inverted-long-fraction": () => numberInput({isDecimalAllowed:true,minValue:"0.10000000000000001",maxValue:"0.1"}),
  "number-bound-hex": () => numberInput({isDecimalAllowed:true,minValue:"0x10"}),
  "number-bound-underscore": () => numberInput({isDecimalAllowed:true,minValue:"1_000"}),
  "number-bound-leading-space": () => numberInput({isDecimalAllowed:true,minValue:" 1"}),
  "number-bound-trailing-space": () => numberInput({isDecimalAllowed:true,minValue:"1 "}),
  "number-bound-nan": () => numberInput({isDecimalAllowed:true,minValue:"NaN"}),
  "number-bound-infinity": () => numberInput({isDecimalAllowed:true,minValue:"Infinity"}),
  "external-multi-focus-false": () => externalMultiSelect({ focusOnLoad: false }),
  "external-multi-focus-true": () => externalMultiSelect({ focusOnLoad: true }),
  "external-query-negative": () => api.ExternalSelect().minQueryLength(-1).build(),
  "external-multi-query-negative": () => api.ExternalMultiSelect().minQueryLength(-1).build(),
  "date-picker-invalid-format": () => api.DatePicker().initialDate("February 29, 2028").build(),
  "time-picker-invalid-format": () => api.TimePicker().initialTime("9:00").build(),
  "time-picker-invalid-range": () => api.TimePicker().initialTime("25:99").build(),
  "static-select-empty-options": () => api.staticSelect({ options: [] }),
  "static-multi-select-empty-options": () => api.staticMultiSelect({ options: [] }),
  "static-select-empty-groups": () => api.staticSelect({ optionGroups: [] }),
  "static-multi-select-empty-groups": () => api.staticMultiSelect({ optionGroups: [] }),
  "plain-text-input-inverted-range": () => api.PlainTextInput().minLength(20).maxLength(10).build(),
  "number-input-inverted-range": () =>
    numberInput({ actionId: "a", isDecimalAllowed: true, minValue: 2, maxValue: 1 }),
  "context-invalid-element": () => contextBlock({ elements: [dividerBlock()] }),
  "input-invalid-element": () =>
    inputBlock({ label: "Label", element: button({ text: "A", actionId: "a" }) }),
  "block-id-too-long": () =>
    dividerBlock({ blockId: "x".repeat(limits.block_id.max_length + 1) }),
  "button-accessibility-label-too-long": () =>
    button({
      text: "A",
      actionId: "a",
      accessibilityLabel: "x".repeat(limits.button.accessibility_label.max_length + 1),
    }),
  "workflow-button-text-too-long": () =>
    workflowButton({
      text: "x".repeat(limits.workflow_button.text.max_length + 1),
      actionId: "run",
      workflow: validWorkflow(),
    }),
  "workflow-button-accessibility-label-too-long": () =>
    workflowButton({
      text: "Run",
      actionId: "run",
      workflow: validWorkflow(),
      accessibilityLabel: "x".repeat(limits.workflow_button.accessibility_label.max_length + 1),
    }),
  "alert-text-too-long": () =>
    alertBlock({ text: "x".repeat(limits.alert.text.max_length + 1) }),
  "card-title-too-long": () =>
    cardBlock({ title: "x".repeat(limits.card.title.max_length + 1) }),
  "card-subtitle-too-long": () =>
    cardBlock({ title: "Card", subtitle: "x".repeat(limits.card.subtitle.max_length + 1) }),
  "card-body-too-long": () =>
    cardBlock({ body: "x".repeat(limits.card.body.max_length + 1) }),
  "card-too-many-actions": () =>
    cardBlock({
      actions: Array.from({ length: limits.card.actions.max_items + 1 }, (_, index) =>
        button({ text: "A", actionId: `a-${index}` }),
      ),
    }),
  "card-subtext-too-long": () =>
    cardBlock({ title: "Card", subtext: "x".repeat(limits.card.subtext.max_length + 1) }),
  "carousel-empty": () => carouselBlock({ elements: [] }),
  "carousel-too-many-cards": () =>
    carouselBlock({
      elements: Array.from({ length: limits.carousel.elements.max_items + 1 }, validCard),
    }),
  "container-title-too-long": () =>
    containerBlock({
      title: "x".repeat(limits.container.title.max_length + 1),
      childBlocks: [dividerBlock()],
    }),
  "container-subtitle-too-long": () =>
    containerBlock({
      title: "Container",
      subtitle: "x".repeat(limits.container.subtitle.max_length + 1),
      childBlocks: [dividerBlock()],
    }),
  "container-too-many-child-blocks": () =>
    containerBlock({
      title: "Container",
      childBlocks: Array.from(
        { length: limits.container.child_blocks.max_items + 1 },
        () => dividerBlock(),
      ),
    }),
  "context-actions-too-many-elements": () =>
    contextActionsBlock({
      elements: Array.from(
        { length: limits.context_actions.elements.max_items + 1 },
        (_, index) => iconButton({ text: "Delete", actionId: `delete-${index}` }),
      ),
    }),
  "feedback-button-text-too-long": () =>
    feedbackButtons({
      positiveButton: feedbackButton({
        text: "x".repeat(limits.feedback_button.text.max_length + 1),
        value: "good",
      }),
      negativeButton: validFeedbackButton(),
    }),
  "feedback-button-value-too-long": () =>
    feedbackButtons({
      positiveButton: feedbackButton({
        text: "Good",
        value: "x".repeat(limits.feedback_button.value.max_length + 1),
      }),
      negativeButton: validFeedbackButton(),
    }),
  "feedback-button-accessibility-label-too-long": () =>
    feedbackButtons({
      positiveButton: feedbackButton({
        text: "Good",
        value: "good",
        accessibilityLabel: "x".repeat(
          limits.feedback_button.accessibility_label.max_length + 1,
        ),
      }),
      negativeButton: validFeedbackButton(),
    }),
  "icon-button-too-many-visible-users": () =>
    iconButton({
      text: "Delete",
      visibleToUserIds: Array.from(
        { length: limits.icon_button.visible_to_user_ids.max_items + 1 },
        (_, index) => `U${index}`,
      ),
    }),
  "icon-button-value-too-long": () =>
    iconButton({
      text: "Delete",
      value: "x".repeat(limits.icon_button.value.max_length + 1),
    }),
  "icon-button-accessibility-label-too-long": () =>
    iconButton({
      text: "Delete",
      accessibilityLabel: "x".repeat(limits.icon_button.accessibility_label.max_length + 1),
    }),
  "data-table-too-few-rows": () =>
    dataTableBlock({ rows: [[rawText("Name")]], caption: "Names" }),
  "data-table-too-many-rows": () =>
    dataTableBlock({
      rows: Array.from({ length: limits.data_table.rows.max_items + 1 }, () => [rawText("A")]),
      caption: "Names",
    }),
  "data-table-too-few-columns": () =>
    dataTableBlock({ rows: [[], []], caption: "Empty" }),
  "data-table-too-many-columns": () =>
    dataTableBlock({
      rows: [0, 1].map(() =>
        Array.from({ length: limits.data_table.columns.max_items + 1 }, () => rawText("A")),
      ),
      caption: "Wide",
    }),
  "data-table-page-size-too-small": () =>
    dataTableBlock({
      rows: validTableRows(),
      caption: "Names",
      pageSize: limits.data_table.page_size.min - 1,
    }),
  "data-table-page-size-too-large": () =>
    dataTableBlock({
      rows: validTableRows(),
      caption: "Names",
      pageSize: limits.data_table.page_size.max + 1,
    }),
  "data-table-cell-text-empty": () =>
    dataTableBlock({ rows: [[rawText("Name")], [rawText("")]], caption: "Names" }),
  "table-layout-fallback-total-too-long": () => message({channel: "C123", blocks: [layoutBlock({label: "Table", rows: [layoutRow({items: [layoutItem({block: tableBlock({rows: [[rawText("😀".repeat(5000))]]})})]})], fallback: [tableBlock({rows: [[rawText("😀".repeat(5001))]]})]})]}),
  "table-content-too-long": () => tableBlock({ rows: [[rawNumber(1, "😀".repeat(10001))]] }),
  "table-total-content-too-long": () => message({ channel: "C123", blocks: [tableBlock({rows: [[rawText("😀".repeat(5000))]]}), tableBlock({rows: [[rawNumber(1, "😀".repeat(5001))]]})] }),
  "data-table-content-too-long": () =>
    dataTableBlock({
      rows: [[rawText("Name")], [rawText("x".repeat(limits.data_table.content.max_length))]],
      caption: "Names",
    }),
  "home-seven-charts": () => homeTab({ blocks: Array.from({ length: 7 }, testChart) }),
  "home-layout-seventh-chart": () => homeTab({
    blocks: [...Array.from({ length: 6 }, testChart),
      layoutBlock({ label: "Layout", rows: [layoutRow({ items: [layoutItem({ block: testChart() })] })] })],
  }),
  "message-too-many-charts": () => message({channel:"C123", blocks:Array.from({length:3}, () => dataVisualizationBlock({title:"Chart",chart:pieChart([chartSegment({label:"A",value:1})])}))}),
  "data-visualization-title-too-long": () =>
    dataVisualizationBlock({
      title: "x".repeat(limits.data_visualization.title.max_length + 1),
      chart: pieChart([chartSegment({ label: "A", value: 1 })]),
    }),
  "pie-chart-empty": () => pieChart([]),
  "pie-chart-too-many-segments": () =>
    pieChart(
      Array.from({ length: limits.data_visualization.segments.max_items + 1 }, (_, index) =>
        chartSegment({ label: `S${index}`, value: 1 }),
      ),
    ),
  "chart-segment-label-too-long": () =>
    chartSegment({
      label: "x".repeat(limits.data_visualization.segment.label.max_length + 1),
      value: 1,
    }),
  "chart-segment-value-not-positive": () => chartSegment({ label: "A", value: 0 }),
  "chart-series-empty": () => lineChart([], validAxis()),
  "chart-duplicate-point-labels": () =>
    lineChart(
      [
        dataSeries({
          name: "Series",
          data: [dataPoint({ label: "A", value: 1 }), dataPoint({ label: "A", value: 2 })],
        }),
      ],
      axisConfig({ categories: ["A", "B"] }),
    ),
  "chart-too-many-series": () =>
    lineChart(
      Array.from({ length: limits.data_visualization.series.max_items + 1 }, (_, index) =>
        validSeries(`S${index}`),
      ),
      validAxis(),
    ),
  "data-series-name-too-long": () =>
    dataSeries({
      name: "x".repeat(limits.data_visualization.series_name.max_length + 1),
      data: [dataPoint({ label: "A", value: 1 })],
    }),
  "data-series-empty": () => dataSeries({ name: "Series", data: [] }),
  "data-series-too-many-points": () =>
    dataSeries({
      name: "Series",
      data: Array.from({ length: limits.data_visualization.data.max_items + 1 }, (_, index) =>
        dataPoint({ label: `P${index}`, value: index }),
      ),
    }),
  "data-point-label-too-long": () =>
    dataPoint({
      label: "x".repeat(limits.data_visualization.point_label.max_length + 1),
      value: 1,
    }),
  "axis-categories-empty": () => axisConfig({ categories: [] }),
  "axis-too-many-categories": () =>
    axisConfig({
      categories: Array.from(
        { length: limits.data_visualization.categories.max_items + 1 },
        (_, index) => `C${index}`,
      ),
    }),
  "axis-category-label-too-long": () =>
    axisConfig({
      categories: ["x".repeat(limits.data_visualization.category_label.max_length + 1)],
    }),
  "axis-label-too-long": () =>
    axisConfig({
      categories: ["A"],
      xLabel: "x".repeat(limits.data_visualization.axis_label.max_length + 1),
    }),
  "plain-text-input-min-length-negative": () =>
    plainTextInput({ actionId: "a", minLength: limits.plain_text_input.min_length.min - 1 }),
  "plain-text-input-min-length-too-large": () =>
    plainTextInput({ actionId: "a", minLength: limits.plain_text_input.min_length.max + 1 }),
  "plain-text-input-max-length-too-small": () =>
    plainTextInput({ actionId: "a", maxLength: limits.plain_text_input.max_length.min - 1 }),
  "rich-text-input-min-lines-too-small": () =>
    richTextInput({ actionId: "a", minLines: limits.rich_text_input.min_lines.min - 1 }),
  "rich-text-input-min-lines-too-large": () =>
    richTextInput({ actionId: "a", minLines: limits.rich_text_input.min_lines.max + 1 }),
  "rich-text-input-max-lines-too-small": () =>
    richTextInput({ actionId: "a", maxLines: limits.rich_text_input.max_lines.min - 1 }),
  "rich-text-input-max-lines-too-large": () =>
    richTextInput({ actionId: "a", maxLines: limits.rich_text_input.max_lines.max + 1 }),
  "multi-select-max-selected-items-too-small": () =>
    staticMultiSelect({
      actionId: "a",
      options: [choice()],
      maxSelectedItems: limits.multi_select.max_selected_items.min - 1,
    }),
  "conversation-filter-include-empty": () => conversationFilter({ include: [] }),
  "conversation-filter-unknown-include": () => conversationFilter({ include: ["channels"] }),
  "workflow-button-missing-action-id": () =>
    workflowButton({ text: "Run", workflow: validWorkflow() } as any),
  "number-input-missing-decimal-flag": () => numberInput({ actionId: "a" } as any),
  "slack-icon-missing-name": () => slackIcon(undefined as any),
  "slack-file-id-malformed": () => slackFile({ id: "F0123456" }),
  "image-element-url-too-long": () =>
    imageElement({
      imageUrl: "x".repeat(limits.image_element.image_url.max_length + 1),
      altText: "Alt",
    }),
  "image-element-alt-text-too-long": () =>
    imageElement({
      imageUrl: validImageUrl,
      altText: "x".repeat(limits.image_element.alt_text.max_length + 1),
    }),
  "image-block-title-too-long": () =>
    imageBlock({
      imageUrl: validImageUrl,
      altText: "Alt",
      title: "x".repeat(limits.image.title.max_length + 1),
    }),
  "image-block-url-and-slack-file": () =>
    imageBlock({
      imageUrl: validImageUrl,
      slackFile: slackFile({ id: "F0123ABC456" }),
      altText: "Alt",
    } as any),
  "image-block-missing-source": () => imageBlock({ altText: "Alt" } as any),
  "container-no-child-blocks": () => containerBlock({ title: "Container", childBlocks: [] }),
  "table-too-many-column-settings": () =>
    tableBlock({
      rows: [[rawText("A")]],
      columnSettings: Array.from(
        { length: limits.table.column_settings.max_items + 1 },
        () => null,
      ),
    }),
  "data-table-row-header-index-negative": () =>
    dataTableBlock({
      rows: validTableRows(),
      caption: "Names",
      rowHeaderColumnIndex: limits.data_table.row_header_column_index.min - 1,
    }),
  // Each table's cells ("Name" plus one long cell) are individually within limits.
  "data-table-total-content-too-long": () =>
    message({
      channel: "C123",
      blocks: [0, 1].map(() =>
        dataTableBlock({
          rows: [
            [rawText("Name")],
            [rawText("x".repeat(limits.data_table.total_content.max_length / 2 + 1 - "Name".length))],
          ],
          caption: "Names",
        }),
      ),
    }),
  "markdown-total-too-long": () =>
    message({
      channel: "C123",
      blocks: [0, 1].map(() =>
        markdownBlock({ text: "x".repeat(limits.markdown.total_text.max_length / 2 + 1) }),
      ),
    }),
  "plan-missing-tasks": () => planBlock({ title: "Plan" } as any),
  "plan-too-many-tasks": () =>
    planBlock({
      title: "Plan",
      tasks: Array.from({ length: limits.plan.tasks.max_items + 1 }, (_, index) =>
        validTask(`task-${index}`),
      ),
    }),
  "plan-duplicate-task-ids": () =>
    planBlock({ title: "Plan", tasks: [validTask("task"), validTask("task")] }),
  "task-card-missing-status": () =>
    taskCardBlock({ taskId: "task", title: "Task" } as any),
  "task-card-pending-status": () =>
    message({
      channel: "C123",
      blocks: [taskCardBlock({ taskId: "task", title: "Task", status: "pending" })],
    }),
  "rich-text-list-indent-negative": () =>
    richTextList({
      elements: [listItem()],
      style: "bullet",
      indent: limits.rich_text_list.indent.min - 1,
    }),
  "rich-text-list-indent-too-large": () =>
    richTextList({
      elements: [listItem()],
      style: "bullet",
      indent: limits.rich_text_list.indent.max + 1,
    }),
  "rich-text-list-offset-negative": () =>
    richTextList({
      elements: [listItem()],
      style: "ordered",
      offset: limits.rich_text_list.offset.min - 1,
    }),
  "rich-text-list-border-negative": () =>
    richTextList({
      elements: [listItem()],
      style: "bullet",
      border: limits.rich_text_list.border.min - 1,
    }),
  "rich-text-list-border-too-large": () =>
    richTextList({
      elements: [listItem()],
      style: "bullet",
      border: limits.rich_text_list.border.max + 1,
    }),
  "rich-text-quote-border-negative": () =>
    richTextQuote([richText("Quote")], { border: limits.rich_text_quote.border.min - 1 }),
  "rich-text-quote-border-too-large": () =>
    richTextQuote([richText("Quote")], { border: limits.rich_text_quote.border.max + 1 }),
  "rich-text-preformatted-border-negative": () =>
    richTextCodeBlock([richText("code")], {
      border: limits.rich_text_preformatted.border.min - 1,
    }),
  "rich-text-preformatted-border-too-large": () =>
    richTextCodeBlock([richText("code")], {
      border: limits.rich_text_preformatted.border.max + 1,
    }),
  "video-thumbnail-url-too-long": () =>
    video({ thumbnailUrl: "x".repeat(limits.video.thumbnail_url.max_length + 1) }),
  "video-url-too-long": () =>
    video({ videoUrl: "x".repeat(limits.video.video_url.max_length + 1) }),
  "video-title-url-too-long": () =>
    video({ titleUrl: "x".repeat(limits.video.title_url.max_length + 1) }),
  "video-provider-icon-url-too-long": () =>
    video({ providerIconUrl: "x".repeat(limits.video.provider_icon_url.max_length + 1) }),
  "view-external-id-too-long": () =>
    homeTab({
      blocks: [dividerBlock()],
      externalId: "x".repeat(limits.view.external_id.max_length + 1),
    }),
  "attachment-missing-blocks": () => attachment({} as any),
};

const invalidManifest = readJson<InvalidManifest>(
  resolve(SPEC_ROOT, "fixtures/invalid/manifest.json"),
);

// Exported functions that intentionally have no entry in coverage.json
// because they do not, by themselves, produce Slack JSON.
const FACTORY_EXCLUSIONS = new Set([
  // Error classes (validation outcomes, not JSON producers).
  "InvalidUsageError",
  "LengthError",
  "OutOfRangeError",
  "MutualExclusivityError",
  "TypeMismatchError",
  "MissingRequiredError",
  // Utilities: text coercion, builder URL, and explicit validation.
  "asText",
  "blockKitBuilderUrl",
  "assertValid",
  "validate",
]);

// Mapping from exported factory function to its capability in coverage.json.
const CAPABILITY_BY_FACTORY: Record<string, string> = {
  actionsBlock: "blocks.actions",
  alertBlock: "blocks.alert",
  authProviderBlock: "blocks.auth_provider",
  cardBlock: "blocks.card",
  carouselBlock: "blocks.carousel",
  containerBlock: "blocks.container",
    layoutBlock: "blocks.layout",
    layoutRow: "objects.layout_row",
    layoutItem: "objects.layout_item",
  contextActionsBlock: "blocks.context_actions",
  contextBlock: "blocks.context",
  dataTableBlock: "blocks.data_table",
  dataVisualizationBlock: "blocks.data_visualization",
  dividerBlock: "blocks.divider",
  fileBlock: "blocks.file",
  headerBlock: "blocks.header",
  imageBlock: "blocks.image",
  inputBlock: "blocks.input",
  markdownBlock: "blocks.markdown",
  planBlock: "blocks.plan",
  richTextBlock: "blocks.rich_text",
  sectionBlock: "blocks.section",
  tableBlock: "blocks.table",
  taskCardBlock: "blocks.task_card",
  videoBlock: "blocks.video",
  // Chart constructors serialize inside the data-visualization block.
  areaChart: "blocks.data_visualization",
  barChart: "blocks.data_visualization",
  lineChart: "blocks.data_visualization",
  pieChart: "blocks.data_visualization",
  button: "elements.button",
  channelMultiSelect: "elements.multi_select_channels",
  channelSelect: "elements.select_channels",
  checkboxes: "elements.checkboxes",
  conversationMultiSelect: "elements.multi_select_conversations",
  conversationSelect: "elements.select_conversations",
  datePicker: "elements.date_picker",
  dateTimePicker: "elements.datetime_picker",
  emailInput: "elements.email_input",
  externalMultiSelect: "elements.multi_select_external",
  externalSelect: "elements.select_external",
  feedbackButton: "objects.feedback_button",
  feedbackButtons: "elements.feedback_buttons",
  fileInput: "elements.file_input",
  iconButton: "elements.icon_button",
  imageElement: "elements.image",
  numberInput: "elements.number_input",
  overflow: "elements.overflow",
  plainTextInput: "elements.plain_text_input",
  radioButtons: "elements.radio_buttons",
  richTextInput: "elements.rich_text_input",
  staticMultiSelect: "elements.multi_select_static",
  staticSelect: "elements.select_static",
  timePicker: "elements.time_picker",
  urlInput: "elements.url_input",
  urlSource: "elements.url_source",
  userMultiSelect: "elements.multi_select_users",
  userSelect: "elements.select_users",
  workflowButton: "elements.workflow_button",
  attachment: "messages.attachment",
  message: "messages.message",
  messageResponse: "messages.message_response",
  webhookMessage: "messages.webhook_message",
  axisConfig: "objects.axis_config",
  chartSegment: "objects.chart_segment",
  columnSettings: "objects.column_settings",
  confirmation: "objects.confirmation",
  conversationFilter: "objects.conversation_filter",
  dataPoint: "objects.data_point",
  dataSeries: "objects.data_series",
  dispatchActionConfiguration: "objects.dispatch_action_configuration",
  inputParameter: "objects.input_parameter",
  mrkdwn: "objects.markdown_text",
  option: "objects.option",
  optionGroup: "objects.option_group",
  plainText: "objects.plain_text",
  rawNumber: "objects.raw_number",
  rawText: "objects.raw_text",
  slackFile: "objects.slack_file",
  slackIcon: "objects.slack_icon",
  trigger: "objects.trigger",
  workflow: "objects.workflow",
  richText: "rich_text.text",
  richTextChannel: "rich_text.channel",
  richTextCodeBlock: "rich_text.code_block",
  richTextEmoji: "rich_text.emoji",
  richTextCitation: "rich_text.citation",
  richTextDate: "rich_text.date",
  richTextColor: "rich_text.color",
  richTextFile: "rich_text.file",
  richTextCanvasMessageUnfurl: "rich_text.canvas_message_unfurl",
  richTextLink: "rich_text.link",
  richTextList: "rich_text.list",
  richTextQuote: "rich_text.quote",
  richTextSection: "rich_text.section",
  richTextUser: "rich_text.user",
  richTextUserGroup: "rich_text.user_group",
  homeTab: "views.home_tab",
  modal: "views.modal",
};

describe("capability registry", () => {
  it("maps every exported factory to a registered capability", () => {
    const exported = Object.entries(api)
      .filter(([, value]) => typeof value === "function")
      .map(([exportName]) => exportName)
      // Fluent builders are PascalCase and produce builders rather than wire JSON.
      .filter(
        (exportName) =>
          !FACTORY_EXCLUSIONS.has(exportName) &&
          !/^[A-Z]/.test(exportName),
      );
    expect(new Set(exported)).toEqual(new Set(Object.keys(CAPABILITY_BY_FACTORY)));
  });

  it("registers every mapped capability in coverage.json, and only those", () => {
    for (const [factory, capability] of Object.entries(CAPABILITY_BY_FACTORY)) {
      expect(coverage.capabilities[capability], `${factory} -> ${capability}`).toBeDefined();
    }
    expect(new Set(Object.values(CAPABILITY_BY_FACTORY))).toEqual(
      new Set(Object.keys(coverage.capabilities)),
    );
  });

  it("keeps the exclusions list disjoint from the mapping", () => {
    for (const excluded of FACTORY_EXCLUSIONS) {
      expect(CAPABILITY_BY_FACTORY[excluded]).toBeUndefined();
    }
  });
});

describe("invalid conformance corpus", () => {
  it("exercises every scalar limit in the shared registry", () => {
    const covered = new Set(invalidManifest.cases.map(({ constraint }) => constraint));
    expect(scalarPaths(limits).filter((path) => !covered.has(path))).toEqual([]);
  });

  it("contains unique case IDs and constraints", () => {
    expect(new Set(invalidManifest.cases.map(({ id }) => id)).size).toBe(
      invalidManifest.cases.length,
    );
    expect(new Set(invalidManifest.cases.map(({ constraint }) => constraint)).size).toBe(
      invalidManifest.cases.length,
    );
  });
  it("has a construction for every case", () => {
    expect(Object.keys(invalidCases).sort()).toEqual(
      invalidManifest.cases.map(({ id }) => id).sort(),
    );
  });

  for (const invalidCase of invalidManifest.cases) {
    it(`${invalidCase.id} -> ${invalidCase.category}`, () => {
      try {
        invalidCases[invalidCase.id]?.();
        expect.fail("construction did not throw");
      } catch (error) {
        expect(error).toBeInstanceOf(InvalidUsageError);
        expect((error as InvalidUsageError).category).toBe(invalidCase.category);
      }
    });
  }
});

function testChart() {
  return dataVisualizationBlock({ title: "Chart", chart: pieChart([chartSegment({ label: "A", value: 1 })]) });
}
