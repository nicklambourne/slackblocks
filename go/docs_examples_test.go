package slackblocks_test

import (
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

func TestExecutableDocumentationExample(t *testing.T) {
	command := exec.Command("go", "run", filepath.Join("..", "docs", "examples", "go", "section_hello.go"))
	actualData, err := command.Output()
	if err != nil {
		t.Fatal(err)
	}
	expectedData, err := os.ReadFile(filepath.Join("..", "docs", "examples", "section_hello.json"))
	if err != nil {
		t.Fatal(err)
	}
	var actual, expected any
	if err := json.Unmarshal(actualData, &actual); err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(expectedData, &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(actual, expected) {
		t.Fatalf("Go docs example differs from shared JSON\nwant: %#v\n got: %#v", expected, actual)
	}
}

func TestResponseURLDocumentationExample(t *testing.T) {
	example := filepath.Join("..", "docs", "examples", "go", "response_url_payloads.go")
	source, err := os.ReadFile(example)
	if err != nil {
		t.Fatal(err)
	}
	guide, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "sending_messages.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(guide), "```go title=\"docs/examples/go/response_url_payloads.go\"\n"+strings.TrimSpace(string(source))+"\n```") {
		t.Fatal("response URL recipe differs from executable example")
	}
	actualData, err := exec.Command("go", "run", example).Output()
	if err != nil {
		t.Fatal(err)
	}
	expectedData, err := os.ReadFile(filepath.Join("..", "docs", "examples", "response_url_payloads.json"))
	if err != nil {
		t.Fatal(err)
	}
	var actual, expected any
	if err := json.Unmarshal(actualData, &actual); err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(expectedData, &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(actual, expected) {
		t.Fatalf("response URL recipe wire mismatch: %s", actualData)
	}
}

func TestButtonPromptDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "agent-prompts.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "promptdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("prompt example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	if wire["agent_prompt"] != "Summarize this incident." || wire["agent_prompt_display"] != "Incident summary" || wire["action_id"] != "summarize_incident" {
		t.Fatalf("prompt example differs: %s", output)
	}
}

func TestChannelTabDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "channel-tabs.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "tabdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("channel tab example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	if wire["tab_id"] != "code" || wire["channel_id"] != "C0261C65XNY" || wire["type"] != "channel" {
		t.Fatalf("channel tab example differs: %s", output)
	}
}

func TestAuthProviderDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "auth-provider.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "authdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("auth provider example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	if wire["is_connected"] != false || wire["value"] != "github" || wire["type"] != "auth_provider" {
		t.Fatalf("auth provider example differs: %s", output)
	}
}

func TestRichTextStylesDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "rich-text-styles.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "styledocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("channel tab example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, map[string]any{"type": "emoji", "name": "wave", "style": map[string]any{"underline": true, "bold": false}}) {
		t.Fatalf("channel tab example differs: %s", output)
	}
}

func TestRichTextDatesDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "rich-text-dates.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "datedocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("channel tab example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, map[string]any{"type": "date", "timestamp": float64(0), "format": "{date_short}", "timezone": "Australia/Sydney", "style": map[string]any{"code": false}}) {
		t.Fatalf("channel tab example differs: %s", output)
	}
}

func TestStaticSearchDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "static-search.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go control recipe")
	}
	directory, err := os.MkdirTemp("internal", "staticSearchdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("static search example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type":"static_select","options":[{"text":{"type":"plain_text","text":"A"},"value":"a"}],"show_search_input":true}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("static search example differs: %s", output)
	}
}

func TestTaskIconsDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "task-icons.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go control recipe")
	}
	directory, err := os.MkdirTemp("internal", "taskIconsdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("task icons example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type":"task_card","block_id":"task","task_id":"read","title":"Read","status":"complete","icon":{"type":"icon","name":"book"},"hide_title":false,"sources":[{"type":"url","url":"https://docs.slack.dev/","text":"Docs"}]}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("task icons example differs: %s", output)
	}
}

func TestInlineStylesDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "inline-styles.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go control recipe")
	}
	directory, err := os.MkdirTemp("internal", "inlineStylesdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("inline styles example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type":"link","style":{"underline":true,"highlight":true,"client_highlight":false,"unlink":false,"code":false},"url":"https://example.com"}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("inline styles example differs: %s", output)
	}
}

func TestRichTextCitationsDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "rich-text-citations.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go control recipe")
	}
	directory, err := os.MkdirTemp("internal", "richTextCitationsdocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("rich text citations example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type":"citation","url":"https://docs.slack.dev/","text":"Developer documentation","details":{"citation_type":"web","display_name":"Slack"}}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("rich text citations example differs: %s", output)
	}
}

func TestDisabledControlsDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "disabled-controls.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go control recipe")
	}
	directory, err := os.MkdirTemp("internal", "controldocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("disabled control example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type":"button","text":{"type":"plain_text","text":"Approve"},"action_id":"approve","disabled":true,"disabled_reason":{"type":"plain_text","text":"Pending"}}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("disabled control example differs: %s", output)
	}
}

func TestRichTextReferencesDocumentation(t *testing.T) {
	source, err := os.ReadFile(filepath.Join("..", "docs", "docs", "usage", "rich-text-references.mdx"))
	if err != nil {
		t.Fatal(err)
	}
	snippet := goFencePattern.FindSubmatch(source)
	if len(snippet) != 2 {
		t.Fatal("missing Go prompt recipe")
	}
	directory, err := os.MkdirTemp("internal", "referencedocs-")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { os.RemoveAll(directory) })
	if err := os.WriteFile(filepath.Join(directory, "main.go"), snippet[1], 0o644); err != nil {
		t.Fatal(err)
	}
	output, err := exec.Command("go", "run", "./"+directory).CombinedOutput()
	if err != nil {
		t.Fatalf("channel tab example failed: %v %s", err, output)
	}
	var wire map[string]any
	if err := json.Unmarshal(output, &wire); err != nil {
		t.Fatal(err)
	}
	var expected map[string]any
	if err := json.Unmarshal([]byte(`{"type": "rich_text_section", "elements": [{"type": "color", "value": "#aBc", "style": {"underline": false}}, {"type": "file", "file_id": "F12345678", "text": "Quarterly notes", "is_skill_invocation": false}, {"type": "canvas_message_unfurl", "root_message_ts": "1797026400.123456", "root_message_channel": "C12345678"}]}`), &expected); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(wire, expected) {
		t.Fatalf("channel tab example differs: %s", output)
	}
}
