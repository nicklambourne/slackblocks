// Checks for composition objects, shared by their factories and by
// the raw-JSON walker, which reaches them through their typed parents.
import vocabulary from "../../spec/vocabulary.json" with { type: "json" };
import limits from "../../spec/limits.json" with { type: "json" };

import { LengthError, TypeMismatchError } from "./errors.js";
import type { JsonObject, JsonValue } from "./types.js";

const SLACK_ICON_NAMES = new Set(vocabulary.slack_icon_names);

export function isSlackIconName(name: unknown): boolean {
  return typeof name === "string" && SLACK_ICON_NAMES.has(name);
}

const CONVERSATION_FILTER_INCLUDES = new Set(["im", "mpim", "private", "public"]);

const SLACK_FILE_ID_PATTERN = /^F[A-Z0-9]{8,}$/;

function objectAt(value: JsonValue, path: string): JsonObject {
  if (value === null || Array.isArray(value) || typeof value !== "object") {
    throw new TypeMismatchError(path, "expected an object");
  }
  return value;
}

export function validateConversationFilter(value: JsonValue, path: string): void {
  const include = objectAt(value, path).include;
  if (include === undefined) return;
  const includePath = `${path}.include`;
  if (!Array.isArray(include)) {
    throw new TypeMismatchError(includePath, "expected an array");
  }
  const minimum = limits.conversation_filter.include.min_items;
  if (include.length < minimum) {
    throw new LengthError(includePath, `${include.length} is less than minimum ${minimum}`);
  }
  include.forEach((entry, index) => {
    if (typeof entry !== "string" || !CONVERSATION_FILTER_INCLUDES.has(entry)) {
      throw new TypeMismatchError(
        `${includePath}[${index}]`,
        "expected im, mpim, private, or public",
      );
    }
  });
}

export function validateSlackFile(value: JsonValue, path: string): void {
  const id = objectAt(value, path).id;
  if (typeof id === "string" && !SLACK_FILE_ID_PATTERN.test(id)) {
    throw new TypeMismatchError(
      `${path}.id`,
      `expected a Slack file ID matching ${SLACK_FILE_ID_PATTERN.source}`,
    );
  }
}

/** Same feedback-choice contract for standalone factories and typed parents. */
export function validateFeedbackButton(value: JsonValue, path: string): void {
  const object = objectAt(value, path);
  const text = objectAt(object.text!, `${path}.text`);
  for (const [field, entry, maximum] of [
    ["text.text", text.text, limits.feedback_button.text.max_length],
    ["value", object.value, limits.feedback_button.value.max_length],
    ["accessibility_label", object.accessibility_label, limits.feedback_button.accessibility_label.max_length],
  ] as const) {
    if (field === "accessibility_label" && entry === undefined) continue;
    if (typeof entry !== "string") throw new TypeMismatchError(`${path}.${field}`, "expected a string");
    if ([...entry].length > maximum) throw new LengthError(`${path}.${field}`, `exceeds maximum ${maximum}`);
  }
}
