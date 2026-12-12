import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { WebClient } from '@slack/web-api';
import { Message, SectionBlock, message, Confirmation, RichTextEmoji, Button, LayoutBlock, LayoutRow, LayoutItem, AlertBlock, RichTextChannel, AuthProviderBlock, RichTextDate, RichTextColor, RichTextFile, RichTextCanvasMessageUnfurl, RichTextSection, RichTextBlock } from '@nicklambourne/slackblocks';

const payload = Message().channel('C_TEST').text('SDK fallback').blocks(SectionBlock().text('SDK body').accessory(Button().text('Ask').agentPrompt('Ask Slackbot').agentPromptDisplay('Summary'))).build();
assert.equal(Confirmation().title('Confirm').text('Proceed?').confirm('Yes').deny('No').style('danger').build().style, 'danger');
assert.equal(RichTextEmoji().name('wave').skinTone(6).build().skin_tone, 6);
if (false) {
  // @ts-expect-error Required destination accepts strings, not numbers.
  Message().channel(42);
  // @ts-expect-error Unknown confirmation styles must fail compilation.
  Confirmation().style('invalid');
}
const received: URLSearchParams[] = [];
const server = createServer(async (request, response) => {
  const chunks: Buffer[] = [];
  for await (const chunk of request) chunks.push(Buffer.from(chunk));
  assert.ok(['/chat.postMessage', '/views.publish'].includes(request.url ?? ''));
  received.push(new URLSearchParams(Buffer.concat(chunks).toString()));
  response.writeHead(200, { 'content-type': 'application/json' });
  response.end(JSON.stringify({ ok: true, channel: 'C_TEST', ts: '123.456' }));
});
server.listen(0, '127.0.0.1');
await once(server, 'listening');
try {
  const address = server.address();
  assert.ok(address && typeof address !== 'string');
  const client = new WebClient('synthetic-local-test', {
    slackApiUrl: `http://127.0.0.1:${address.port}/`, retryConfig: { retries: 0 },
  });
  await client.chat.postMessage(payload);
  await client.chat.postMessage(message({ channel: 'C_TEST', text: 'Legacy factory' }));
  const layout = LayoutBlock().label('SDK layout').rows(LayoutRow().items(LayoutItem().block(SectionBlock().text('Native child')).width('wide').horizontalAlignment('end'))).fallback(SectionBlock().text('Fallback')).build();
  const layoutPayload = Message().channel('C_TEST').text('Layout fallback').blocks(layout).build();
  await client.chat.postMessage(layoutPayload);
  const homeAlert = AlertBlock().text('Home notice').level('info').build();
  await client.views.publish({ user_id: 'U_TEST', view: { type: 'home', blocks: [homeAlert] } });
  assert.deepEqual(JSON.parse(received[3]?.get('view') ?? 'null'), { type: 'home', blocks: [homeAlert] });
  const tab = RichTextChannel().id('C_TEST').tabId('code').style({ highlight: false, clientHighlight: false }).build();
  const tabBlocks = [{ type: 'rich_text' as const, elements: [{ type: 'rich_text_section' as const, elements: [tab] }] }];
  await client.chat.postMessage({ channel: 'C_TEST', text: 'Code tab', blocks: tabBlocks });
  assert.deepEqual(JSON.parse(received[4]?.get('blocks') ?? 'null'), tabBlocks);
  const provider = AuthProviderBlock().value('github').name('GitHub').isConnected(false)
    .authUrl('https://example.com/connect').fallback(SectionBlock().text('Connect GitHub')).build();
  const connected: boolean = provider.is_connected;
  assert.equal(connected, false);
  await client.views.publish({ user_id: 'U_TEST', view: { type: 'home', blocks: [provider] } });
  assert.deepEqual(JSON.parse(received[5]?.get('view') ?? 'null'), { type: 'home', blocks: [provider] });
  const date = RichTextDate().timestamp(0).format('{date_long} at {time}').timezone('Australia/Sydney').fallback('Epoch').url('https://example.com/event').style({code:false,underline:false}).build();
  const dateBlock = RichTextBlock().elements(RichTextSection().elements(date)).build();
  await client.chat.postMessage({channel:'C_TEST',text:'Date',blocks:[dateBlock]});
  assert.deepEqual(JSON.parse(received[6]?.get('blocks') ?? 'null'), [dateBlock]);
  const file = RichTextFile().fileId('F12345678').isSkillInvocation(false).build();
  const canvas = RichTextCanvasMessageUnfurl().rootMessageTs('1.12345678901234567890').rootMessageChannel('C12345678').build();
  const fileId: string = file.file_id;
  const invocation: boolean | undefined = file.is_skill_invocation;
  const timestamp: string = canvas.root_message_ts;
  const rootChannel: string = canvas.root_message_channel;
  assert.equal(fileId, 'F12345678');
  assert.equal(invocation, false);
  assert.equal(timestamp, '1.12345678901234567890');
  assert.equal(rootChannel, 'C12345678');
  assert.ok(!('fileId' in file) && !('isSkillInvocation' in file));
  assert.ok(!('rootMessageTs' in canvas) && !('rootMessageChannel' in canvas));
  const references = RichTextSection().elements([
    RichTextColor().value('#aBc').style({underline:false}).build(),
    file,
    canvas,
  ]).build();
  const referenceBlock = RichTextBlock().elements(references).build();
  await client.chat.postMessage({channel:'C_TEST',text:'References',blocks:[referenceBlock]});
  assert.deepEqual(JSON.parse(received[7]?.get('blocks') ?? 'null'), [referenceBlock]);
  assert.equal(received.length, 8);
  assert.deepEqual(JSON.parse(received[2]?.get('blocks') ?? 'null'), [layout]);
  const blocks = JSON.parse(received[0]?.get('blocks') ?? 'null');
  assert.equal(blocks[0].accessory.agent_prompt, 'Ask Slackbot');
  assert.equal(blocks[0].accessory.agent_prompt_display, 'Summary');
  assert.equal(received[0]?.get('channel'), 'C_TEST');
  assert.equal(received[0]?.get('text'), 'SDK fallback');
  assert.deepEqual(JSON.parse(received[0]?.get('blocks') ?? 'null'), payload.blocks);
  console.log('Installed package: strict SDK types and eight loopback HTTP requests passed');
} finally {
  server.close();
  await once(server, 'close');
}
