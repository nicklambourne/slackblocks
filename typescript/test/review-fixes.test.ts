import { describe, expect, it } from "vitest";

import limits from "../../spec/limits.json" with { type: "json" };
import * as slackblocks from "../src/index.js";
import {
  assertValid,
  attachment,
  barChart,
  axisConfig,
  button,
  cardBlock,
  checkboxes,
  Color,
  containerBlock,
  dataPoint,
  dataSeries,
  dataTableBlock,
  dividerBlock,
  fileInput,
  headerBlock,
  imageBlock,
  inputBlock,
  InvalidUsageError,
  LengthError,
  message,
  MissingRequiredError,
  mrkdwn,
  option,
  OutOfRangeError,
  planBlock,
  radioButtons,
  rawText,
  richTextList,
  richTextSection,
  richText,
  sectionBlock,
  staticSelect,
  tableBlock,
  taskCardBlock,
  timePicker,
  TypeMismatchError,
  userMultiSelect,
  validate,
  webhookMessage,
} from "../src/index.js";

const choice = (value = "a") => option({ text: "A", value });
const listItem = () => richTextSection([richText("Item")]);

describe("message metadata payloads", () => {
  it("round-trips event_payload contents verbatim while snake-casing metadata keys", () => {
    const payload = message({
      channel: "C0123456",
      metadata: {
        eventType: "x",
        eventPayload: { myCamelKey: "v", type: "card", URLValue: 1 },
      },
    });
    expect(payload.metadata).toEqual({
      event_type: "x",
      event_payload: { myCamelKey: "v", type: "card", URLValue: 1 },
    });
  });

  it("keeps nested event_payload structures untouched", () => {
    const payload = webhookMessage({
      metadata: {
        eventType: "deploy",
        eventPayload: { steps: [{ stepName: "build", type: "divider" }] },
      },
    });
    expect(payload.metadata).toEqual({
      event_type: "deploy",
      event_payload: { steps: [{ stepName: "build", type: "divider" }] },
    });
  });

  it("skips event_payload contents when validating raw JSON", () => {
    expect(
      validate({
        channel: "C0123456",
        metadata: {
          event_type: "x",
          event_payload: { type: "card", value: Number.NaN },
        },
      }),
    ).toBe(true);
  });
});

describe("factory type ownership", () => {
  it("ignores a caller-supplied type field", () => {
    const element = button({ text: "A", actionId: "a", type: "divider" } as never);
    expect(element.type).toBe("button");
  });

  it("rejects unknown input fields at compile time", () => {
    // @ts-expect-error excess properties are not part of ButtonInput
    expect(button({ text: "A", actionId: "a", totallyBogus: 1 }).type).toBe("button");
  });
});

describe("input-compatible elements", () => {
  it("accepts file inputs and time pickers", () => {
    expect(
      inputBlock({ label: "Files", element: fileInput({ actionId: "f" }) }).type,
    ).toBe("input");
    expect(
      inputBlock({ label: "Time", element: timePicker({ actionId: "t" }) }).type,
    ).toBe("input");
  });

  it("still rejects non-input elements", () => {
    expect(() => inputBlock({ label: "Nope", element: dividerBlock() })).toThrowError(
      TypeMismatchError,
    );
  });
});

describe("image blocks", () => {
  it("requires alt text at runtime", () => {
    expect(() =>
      (imageBlock as (input: unknown) => unknown)({
        imageUrl: "https://example.com/image.png",
      }),
    ).toThrowError(MissingRequiredError);
    // @ts-expect-error altText is required
    void (() => imageBlock({ imageUrl: "https://example.com/image.png" }));
  });

  it("accepts an image with alt text", () => {
    expect(
      imageBlock({ imageUrl: "https://example.com/image.png", altText: "An image" }).type,
    ).toBe("image");
  });
});

describe("rich-text lists", () => {
  it("requires a style", () => {
    expect(() =>
      (richTextList as (input: unknown) => unknown)({ elements: [listItem()] }),
    ).toThrowError(MissingRequiredError);
    // @ts-expect-error style is required
    void (() => richTextList({ elements: [listItem()] }));
  });

  it("accepts bullet and ordered styles", () => {
    expect(richTextList({ elements: [listItem()], style: "bullet" }).style).toBe("bullet");
    expect(richTextList({ elements: [listItem()], style: "ordered" }).style).toBe("ordered");
  });
});

describe("table blocks", () => {
  const row = (...cells: string[]) => cells.map((cell) => rawText(cell));

  it("accepts a rectangular table with matching column settings", () => {
    expect(
      tableBlock({
        rows: [row("Name", "Role"), row("Alice", "Admin")],
        columnSettings: [{ is_wrapped: true }, { align: "right" }],
      }).type,
    ).toBe("table");
  });

  it("accepts ragged rows", () => {
    expect(tableBlock({ rows: [row("Name", "Role"), row("Alice")] }).rows).toHaveLength(2);
  });

  it("rejects more than 100 rows", () => {
    expect(() =>
      tableBlock({ rows: Array.from({ length: 101 }, () => row("A")) }),
    ).toThrowError(LengthError);
  });

  it("rejects rows wider than 20 cells", () => {
    expect(() =>
      tableBlock({ rows: [Array.from({ length: 21 }, () => rawText("A"))] }),
    ).toThrowError(LengthError);
  });

  it("accepts fewer or more column settings than columns", () => {
    expect(
      tableBlock({ rows: [row("Name", "Role")], columnSettings: [{ align: "left" }] }).type,
    ).toBe("table");
    expect(
      tableBlock({
        rows: [row("Name")],
        columnSettings: [{ align: "left" }, { align: "right" }],
      }).type,
    ).toBe("table");
  });

  it("rejects unsupported cell types", () => {
    expect(() => tableBlock({ rows: [[dividerBlock()]] })).toThrowError(TypeMismatchError);
  });
});

describe("data table blocks", () => {
  it("rejects column settings in raw JSON", () => {
    const table = {
      type: "data_table",
      caption: "People",
      rows: [[{ type: "raw_text", text: "Name" }], [{ type: "raw_text", text: "Ada" }]],
    };
    expect(validate(table)).toBe(true);
    expect(() => assertValid({ ...table, column_settings: [{ align: "left" }] })).toThrowError(
      InvalidUsageError,
    );
  });
});

describe("video blocks", () => {
  it("accepts empty alt text and alt text at the maximum length", () => {
    for (const altText of ["", "x".repeat(limits.video.alt_text.max_length)]) {
      expect(
        validate({
          type: "video",
          alt_text: altText,
          thumbnail_url: "https://example.com/thumbnail.png",
          title: { type: "plain_text", text: "Title" },
          video_url: "https://example.com/video.mp4",
        }),
      ).toBe(true);
    }
  });
});

describe("raw JSON validation", () => {
  it("rejects known objects with missing required fields", () => {
    expect(validate({ type: "header" })).toBe(false);
    expect(validate({ type: "button", action_id: "a" })).toBe(false);
    expect(validate({ type: "rich_text_input" })).toBe(false);
    expect(validate({ type: "image", alt_text: "x" })).toBe(false);
    expect(validate({ type: "image", image_url: "https://example.com/a.png" })).toBe(false);
    expect(validate({ type: "input", label: { type: "plain_text", text: "L" } })).toBe(false);
    expect(validate({ type: "markdown" })).toBe(false);
    expect(validate({ type: "video", alt_text: "A" })).toBe(false);
    expect(validate({ type: "file" })).toBe(false);
    expect(validate({ type: "overflow", action_id: "a" })).toBe(false);
    expect(validate({ type: "modal", blocks: [{ type: "divider" }] })).toBe(false);
  });

  it("reports missing required fields with the missing-required category", () => {
    expect(() => assertValid({ type: "header" })).toThrowError(MissingRequiredError);
    expect(() => assertValid({ type: "button", action_id: "a" })).toThrowError(
      MissingRequiredError,
    );
  });

  it("validates option entries reached through typed parents", () => {
    expect(() =>
      assertValid({
        type: "static_select",
        action_id: "a",
        options: [{ text: { type: "plain_text", text: "A" } }],
      }),
    ).toThrowError(MissingRequiredError);
    expect(() =>
      assertValid({
        type: "static_select",
        action_id: "a",
        options: [{ text: { type: "plain_text", text: "x".repeat(76) }, value: "a" }],
      }),
    ).toThrowError(LengthError);
    expect(
      validate({
        type: "static_select",
        action_id: "a",
        options: [{ text: { type: "plain_text", text: "A" }, value: "a" }],
      }),
    ).toBe(true);
  });

  it("validates option-group entries reached through typed parents", () => {
    expect(() =>
      assertValid({
        type: "multi_static_select",
        action_id: "a",
        option_groups: [{ options: [{ text: { type: "plain_text", text: "A" }, value: "a" }] }],
      }),
    ).toThrowError(MissingRequiredError);
    expect(() =>
      assertValid({
        type: "multi_static_select",
        action_id: "a",
        option_groups: [{ label: { type: "plain_text", text: "Group" }, options: [] }],
      }),
    ).toThrowError(LengthError);
  });

  it("validates confirm objects reached through typed parents", () => {
    expect(() =>
      assertValid({
        type: "button",
        text: { type: "plain_text", text: "A" },
        action_id: "a",
        confirm: { title: { type: "plain_text", text: "Sure?" } },
      }),
    ).toThrowError(MissingRequiredError);
    expect(() =>
      assertValid({
        type: "button",
        text: { type: "plain_text", text: "A" },
        action_id: "a",
        confirm: {
          title: { type: "plain_text", text: "x".repeat(101) },
          text: { type: "mrkdwn", text: "Really?" },
          confirm: { type: "plain_text", text: "Yes" },
          deny: { type: "plain_text", text: "No" },
        },
      }),
    ).toThrowError(LengthError);
    expect(
      validate({
        type: "button",
        text: { type: "plain_text", text: "A" },
        action_id: "a",
        confirm: {
          title: { type: "plain_text", text: "Sure?" },
          text: { type: "mrkdwn", text: "Really?" },
          confirm: { type: "plain_text", text: "Yes" },
          deny: { type: "plain_text", text: "No" },
        },
      }),
    ).toBe(true);
  });
});

describe("Unicode length limits", () => {
  it("counts code points instead of UTF-16 code units", () => {
    expect(headerBlock({ text: "😀".repeat(100) }).type).toBe("header");
    expect(() => headerBlock({ text: "😀".repeat(151) })).toThrowError(LengthError);
    expect(option({ text: "😀".repeat(75), value: "a" }).value).toBe("a");
  });
});

describe("empty optional collection parity", () => {
  it("omits empty section fields and enforces the text-or-fields rule", () => {
    expect(sectionBlock({ text: "Hi", fields: [] })).not.toHaveProperty("fields");
    expect(() => sectionBlock({ fields: [] })).toThrowError(MissingRequiredError);
  });

  it("omits empty message blocks and attachments", () => {
    const payload = message({ channel: "C1", blocks: [], attachments: [] });
    expect(payload).not.toHaveProperty("blocks");
    expect(payload).not.toHaveProperty("attachments");
  });

  it("keeps empty webhook message collections, matching Python", () => {
    expect(webhookMessage({ blocks: [], attachments: [] })).toEqual({
      blocks: [],
      attachments: [],
    });
  });

  it("rejects an attachment whose blocks are empty", () => {
    expect(() => attachment({ blocks: [] })).toThrowError(MissingRequiredError);
  });

  it("rejects empty static choices but omits empty initial selections", () => {
    expect(() => staticSelect({ actionId: "a", options: [] })).toThrowError(LengthError);
    expect(() => staticSelect({ actionId: "a", optionGroups: [] })).toThrowError(LengthError);
    expect(
      checkboxes({ actionId: "a", options: [choice()], initialOptions: [] }),
    ).not.toHaveProperty("initial_options");
    expect(userMultiSelect({ actionId: "a", initialUsers: [] })).not.toHaveProperty(
      "initial_users",
    );
  });
});

describe("null handling", () => {
  it("drops null fields from the wire format", () => {
    expect(
      sectionBlock({ text: "Hi", accessory: null as never }),
    ).not.toHaveProperty("accessory");
    expect(message({ channel: "C1", metadata: null as never })).not.toHaveProperty(
      "metadata",
    );
  });
});

describe("non-finite numbers", () => {
  it("rejects non-finite chart values", () => {
    expect(() =>
      assertValid({
        type: "pie",
        segments: [{ label: "A", value: Number.POSITIVE_INFINITY }],
      }),
    ).toThrowError(TypeMismatchError);
    expect(() => dataPoint({ label: "A", value: Number.NaN })).toThrowError(
      TypeMismatchError,
    );
  });

  it("rejects non-finite values in generic numeric fields", () => {
    expect(() =>
      richTextList({ elements: [listItem()], style: "bullet", border: Number.NaN }),
    ).toThrowError(TypeMismatchError);
    expect(validate({ type: "divider", block_id: "b", weight: Number.NaN })).toBe(false);
  });
});

describe("checkbox and radio option counts", () => {
  it("rejects zero options", () => {
    expect(() => checkboxes({ actionId: "a", options: [] })).toThrowError(LengthError);
    expect(() => radioButtons({ actionId: "a", options: [] })).toThrowError(LengthError);
  });

  it("rejects more than ten options", () => {
    const options = Array.from({ length: 11 }, (_, index) => choice(`v${index}`));
    expect(() => checkboxes({ actionId: "a", options })).toThrowError(LengthError);
    expect(() => radioButtons({ actionId: "a", options })).toThrowError(LengthError);
  });

  it("accepts between one and ten options", () => {
    const options = Array.from({ length: 10 }, (_, index) => choice(`v${index}`));
    expect(checkboxes({ actionId: "a", options }).type).toBe("checkboxes");
    expect(radioButtons({ actionId: "a", options }).type).toBe("radio_buttons");
  });
});

describe("option URLs", () => {
  it("enforces the 3000-character URL limit", () => {
    expect(() =>
      option({ text: "A", value: "a", url: `https://example.com/${"x".repeat(3000)}` }),
    ).toThrowError(LengthError);
    expect(option({ text: "A", value: "a", url: "https://example.com" }).url).toBe(
      "https://example.com",
    );
  });
});

describe("OutOfRangeError", () => {
  it("replaces the RangeError export and keeps its category", () => {
    expect("RangeError" in slackblocks).toBe(false);
    try {
      fileInput({ actionId: "a", maxFiles: 11 });
      expect.fail("construction did not throw");
    } catch (error) {
      expect(error).toBeInstanceOf(OutOfRangeError);
      expect((error as OutOfRangeError).category).toBe("out-of-range");
    }
  });
});

describe("attachment colors", () => {
  it("accepts hex colors and normalizes bare hex codes", () => {
    expect(attachment({ blocks: [dividerBlock()], color: "#ff0000" }).color).toBe("#ff0000");
    expect(attachment({ blocks: [dividerBlock()], color: "ff0000" }).color).toBe("#ff0000");
    expect(attachment({ blocks: [dividerBlock()], color: Color.GOOD }).color).toBe("good");
  });

  it("rejects invalid colors", () => {
    expect(() => attachment({ blocks: [dividerBlock()], color: "red" })).toThrowError(
      TypeMismatchError,
    );
    expect(() => attachment({ blocks: [dividerBlock()], color: "#ff00" })).toThrowError(
      TypeMismatchError,
    );
  });

  it("mirrors the Python Color values", () => {
    expect(Color.RED).toBe("#ff0000");
    expect(Color.DANGER).toBe("danger");
    expect(Color.BLACK).toBe("#000000");
  });
});

describe("data table captions", () => {
  const rows = [[rawText("Name")], [rawText("Alice")]];

  it("rejects an empty caption", () => {
    expect(() => dataTableBlock({ rows, caption: "" })).toThrowError(LengthError);
  });

  it("reports a missing caption as missing-required", () => {
    expect(() =>
      assertValid({
        type: "data_table",
        rows: [[{ type: "raw_text", text: "Name" }], [{ type: "raw_text", text: "Alice" }]],
        page_size: 5,
        row_header_column_index: 0,
      }),
    ).toThrowError(MissingRequiredError);
  });
});

describe("dispatch action configuration", () => {
  it("reports a missing trigger list as missing-required", () => {
    expect(() =>
      assertValid({ type: "plain_text_input", action_id: "a", dispatch_action_config: {} }),
    ).toThrowError(MissingRequiredError);
  });
});

describe("card and container text coercion", () => {
  it("matches the Python coercion defaults", () => {
    expect(cardBlock({ title: "T", subtitle: "S", body: "B" })).toMatchObject({
      title: { type: "mrkdwn", text: "T" },
      subtitle: { type: "mrkdwn", text: "S" },
      body: { type: "mrkdwn", text: "B" },
    });
    expect(
      containerBlock({ title: "T", subtitle: "S", childBlocks: [dividerBlock()] }),
    ).toMatchObject({
      title: { type: "plain_text", text: "T" },
      subtitle: { type: "mrkdwn", text: "S" },
    });
  });
});

describe("axis chart validation", () => {
  it("still rejects series that do not match the axis categories", () => {
    const series = dataSeries({ name: "S", data: [dataPoint({ label: "B", value: 1 })] });
    expect(() => barChart([series], axisConfig({ categories: ["A"] }))).toThrowError(
      InvalidUsageError,
    );
  });

  it("still rejects duplicate series names", () => {
    const series = () =>
      dataSeries({ name: "S", data: [dataPoint({ label: "A", value: 1 })] });
    expect(() =>
      barChart([series(), series()], axisConfig({ categories: ["A"] })),
    ).toThrowError(InvalidUsageError);
  });
});

describe("text object coercion helpers", () => {
  it("keeps explicit text objects unchanged", () => {
    const block = sectionBlock({ text: mrkdwn("*Hi*") });
    expect(block.text).toEqual({ type: "mrkdwn", text: "*Hi*" });
  });
});

describe("raw JSON validation aligned with Slack's blocks.validate", () => {
  const markdown = (length: number) => ({ type: "markdown", text: "x".repeat(length) });
  const table = (length: number) => ({
    type: "data_table",
    caption: "Names",
    rows: [
      [{ type: "raw_text", text: "Name" }],
      [{ type: "raw_text", text: "x".repeat(length - "Name".length) }],
    ],
  });
  const task = (taskId: string, status: string) => ({ task_id: taskId, title: "Task", status });

  it("applies the message-wide markdown and data table totals", () => {
    const half = limits.markdown.total_text.max_length / 2;
    expect(validate({ blocks: [markdown(half), markdown(half)] })).toBe(true);
    expect(validate({ blocks: [markdown(half), markdown(half + 1)] })).toBe(false);
    expect(
      validate({ attachments: [{ blocks: [markdown(half)] }], blocks: [markdown(half + 1)] }),
    ).toBe(false);
    const tableHalf = limits.data_table.total_content.max_length / 2;
    expect(validate({ blocks: [table(tableHalf), table(tableHalf)] })).toBe(true);
    expect(validate({ blocks: [table(tableHalf), table(tableHalf + 1)] })).toBe(false);
    expect(() =>
      webhookMessage({ blocks: [markdown(half), markdown(half + 1)] }),
    ).toThrowError(LengthError);
  });

  it("requires attachment blocks in a message payload", () => {
    expect(() => assertValid({ attachments: [{ color: "#ff0000" }] })).toThrowError(
      MissingRequiredError,
    );
  });

  it("allows pending status only for plan tasks", () => {
    const pendingCard = { type: "task_card", ...task("a", "pending") };
    expect(validate({ type: "plan", title: "Plan", tasks: [task("a", "pending")] })).toBe(true);
    expect(validate(pendingCard)).toBe(true);
    expect(validate({ blocks: [pendingCard] })).toBe(false);
    expect(validate({ attachments: [{ blocks: [pendingCard] }] })).toBe(false);
    expect(() =>
      planBlock({
        title: "Plan",
        tasks: [taskCardBlock({ taskId: "a", title: "Task", status: "pending" })],
      }),
    ).not.toThrow();
    expect(() =>
      message({
        channel: "C1",
        blocks: [taskCardBlock({ taskId: "a", title: "Task", status: "pending" })],
      }),
    ).toThrowError(TypeMismatchError);
    expect(() =>
      assertValid({ type: "plan", title: "Plan", tasks: [{ task_id: "a", title: "Task" }] }),
    ).toThrowError(MissingRequiredError);
  });

  it("checks Slack file IDs, conversation filters, icons, and file sources in context", () => {
    expect(
      validate({ type: "image", alt_text: "Alt", slack_file: { id: "F0123456" } }),
    ).toBe(false);
    expect(
      validate({ type: "image", alt_text: "Alt", slack_file: { id: "F0123ABC456" } }),
    ).toBe(true);
    expect(() =>
      assertValid({
        type: "conversations_select",
        action_id: "a",
        filter: { include: ["channels"] },
      }),
    ).toThrowError(TypeMismatchError);
    expect(() =>
      assertValid({
        type: "card",
        title: { type: "mrkdwn", text: "Card" },
        slack_icon: { type: "icon" },
      }),
    ).toThrowError(MissingRequiredError);
    expect(() => assertValid({ type: "file", external_id: "ABC" })).toThrowError(
      MissingRequiredError,
    );
  });

  it("requires a rich_text block as a rich text input's initial value", () => {
    expect(() =>
      assertValid({
        type: "rich_text_input",
        action_id: "a",
        initial_value: { type: "text", text: "Hello" },
      }),
    ).toThrowError(TypeMismatchError);
  });

  it("allows input blocks in messages and data visualizations in App Home", () => {
    const input = {
      type: "input",
      label: { type: "plain_text", text: "Name" },
      element: { type: "plain_text_input", action_id: "name" },
    };
    expect(message({ channel: "C1", blocks: [input] }).blocks).toHaveLength(1);
    const chart = {
      type: "data_visualization",
      title: "Share",
      chart: { type: "pie", segments: [{ label: "A", value: 1 }] },
    };
    expect(slackblocks.homeTab({ blocks: [chart] }).type).toBe("home");
  });
});


describe("plain-table extension text", () => {
  it("keeps opaque fields outside table and message budgets", () => {
    const cell = { type: "raw_number", value: 42, text: "42", audit: { text: "x".repeat(10001) } };
    const table = { type: "table", rows: [[cell]] };
    expect(() => assertValid(table)).not.toThrow();
    expect(() => assertValid({ blocks: [table] })).not.toThrow();
  });
});

it("counts only modeled chart positions on Home", () => {
  const chart = {
    type: "data_visualization",
    title: "Share",
    chart: { type: "pie", segments: [{ label: "A", value: 1 }] },
  };
  const blocks = Array.from({ length: 6 }, () => chart);
  const audit = { type: "divider", audit: chart };
  expect(() => assertValid({ type: "home", blocks: [...blocks, audit] })).not.toThrow();
  expect(() => assertValid({ type: "home", blocks: [...blocks, chart] })).toThrow(slackblocks.LengthError);
});
