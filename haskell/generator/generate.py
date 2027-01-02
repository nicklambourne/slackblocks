#!/usr/bin/env python3
"""Generate Haskell's native model API directly from the shared contract."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "haskell"
NAMES = {"Text": "TextObject", "Option": "SelectOption", "OptionGroup": "SelectOptionGroup", "Confirmation": "ConfirmationDialogue"}


def name(value):
    return NAMES.get(value, value)


def lower(value):
    return value[0].lower() + value[1:]


def camel(value):
    return "".join(part[:1].upper() + part[1:].lower() for part in value.split("_"))


def string(value):
    # Haskell string literals use decimal Unicode escapes rather than JSON's \u.
    return '"' + ''.join('\\"' if c == '"' else '\\\\' if c == '\\' else '\\n' if c == '\n' else c if 32 <= ord(c) < 127 else '\\' + str(ord(c)) + '\\&' for c in value) + '"'


def hslist(values):
    return "[" + ", ".join(values) + "]"


def native(field):
    kind = field["kind"]
    if kind == "string": return "Text"
    if kind == "boolean": return "Bool"
    if kind in {"int", "long"}: return "Integer"
    if kind in {"number", "double"}: return "Scientific"
    if kind in {"object", "text", "enum"}: return name(field["type"])
    if kind == "list" and field["type"] == "TaskCardBlock": return "[PlanTask]"
    if kind == "list" and field.get("nullableItems"): return "[Maybe " + name(field["type"]) + "]"
    if kind in {"list", "textList"}: return "[" + name(field["type"]) + "]"
    if kind == "rows": return "[[" + name(field["type"]) + "]]"
    if kind == "stringList": return "[Text]"
    if kind == "map": return "Map Text Value"
    if kind == "style": return "RichTextElementStyle" if "underline" in field.get("flags", []) else "RichTextStyle"
    raise ValueError(f"Unknown field kind {kind}")


def fieldname(t, f):
    return lower(name(t["name"])) + f["method"][:1].upper() + f["method"][1:]


def default(t, f, enums):
    value = t.get("defaults", {}).get(f["wire"])
    if value is None: return "Nothing"
    if f["kind"] == "enum": value = name(f["type"]) + camel(value)
    elif isinstance(value, bool): value = str(value)
    elif isinstance(value, str): value = string(value)
    else: value = str(value)
    return "Just (" + value + ")"


def resolve(model):
    names = [name(x['name']) for key in ('types', 'enums', 'interfaces') for x in model[key]]
    if len(names) != len(set(names)): raise ValueError("Type name collision")
    for enum in model['enums']:
        constructors = [camel(c['wire']) for c in enum['constants']]
        if not constructors or len(constructors) != len(set(constructors)):
            raise ValueError("Enum constructor collision or empty enum")
    roles = {r['name']: [] for r in model['interfaces']}
    for t in model['types']:
        fields = [fieldname(t, f) for f in t['fields']]
        if len(fields) != len(set(fields)): raise ValueError("Field name collision")
        for f in t['fields']:
            native(f)
            if f.get('type') and name(f['type']) not in names: raise ValueError("Unknown field type")
        memberships = set(t['implements'])
        if t['package'] == 'block': memberships.add('Block')
        if t['package'] == 'element': memberships.add('Element')
        for r in sorted(memberships): roles[r].append(t)
    for role, members in roles.items():
        tags = [t['wireType'] for t in members]
        if len(set(tags)) != len(tags): raise ValueError(f"Ambiguous role {role}")
    return {r: ts for r, ts in roles.items() if ts}


def emoji_source():
    # Preserve the public three-field construction record. The checked value
    # stores style natively; its legacy projection retains style for edit/rebuild.
    return r'''
-- | An emoji inside rich text. Supports an optional checked inline style.
data RichTextEmoji = CheckedRichTextEmoji RichTextEmojiFields (Maybe RichTextElementStyle) deriving (Eq, Show)
-- | Existing editable construction input. Use 'withRichTextEmojiStyle' for typed styling.
data RichTextEmojiFields = RichTextEmojiFields
  { richTextEmojiName :: Text -- ^ Required. Emoji shortcode, without colons.
  , richTextEmojiSkinTone :: Maybe Integer -- ^ Optional; Nothing omits the field. Factory default: Nothing. Skin tone from 1 to 6.
  , richTextEmojiExtensions :: Map Text Value -- ^ Extensions. The legacy inspection projection carries style here so edit/rebuild preserves it.
  } deriving (Eq, Show)
-- | Start an emoji with no skin tone, extensions or style.
richTextEmoji :: Text -> RichTextEmojiFields
richTextEmoji name = RichTextEmojiFields name Nothing Map.empty
-- | Inspect legacy construction fields. Style is preserved in extensions for a lossless rebuild.
-- New code reads and edits style with 'richTextEmojiStyle' and 'withRichTextEmojiStyle'.
inspectRichTextEmoji :: RichTextEmoji -> RichTextEmojiFields
inspectRichTextEmoji (CheckedRichTextEmoji fields style) =
  fields { richTextEmojiExtensions = maybe (richTextEmojiExtensions fields) (\value -> Map.insert "style" (toJSON value) (richTextEmojiExtensions fields)) style }
-- | Optional; Nothing omits the field. Factory default: Nothing. Get the native checked emoji style.
richTextEmojiStyle :: RichTextEmoji -> Maybe RichTextElementStyle
richTextEmojiStyle (CheckedRichTextEmoji _ style) = style
-- | Replace or remove the style; unsupported flags, including explicit False, fail validation.
withRichTextEmojiStyle :: Maybe RichTextElementStyle -> RichTextEmoji -> Result RichTextEmoji
withRichTextEmojiStyle style (CheckedRichTextEmoji fields _) = checkedRichTextEmoji fields style
-- | Validate legacy fields and recover any style retained by 'inspectRichTextEmoji'.
buildRichTextEmoji :: RichTextEmojiFields -> Result RichTextEmoji
buildRichTextEmoji fields = do
  style <- case Map.lookup "style" (richTextEmojiExtensions fields) of
    Nothing -> pure Nothing
    Just Null -> pure Nothing
    Just value -> Just <$> atField "style" (fromSlackJSON value)
  let clean = fields {richTextEmojiExtensions = Map.delete "style" (richTextEmojiExtensions fields)}
  checkedRichTextEmoji clean style
checkedRichTextEmoji :: RichTextEmojiFields -> Maybe RichTextElementStyle -> Result RichTextEmoji
checkedRichTextEmoji fields style = do
  checkExtensions ["name", "skin_tone", "style"] (richTextEmojiExtensions fields)
  let value = CheckedRichTextEmoji fields style
  validateFields "RichTextEmoji" (toJSON value)
  pure value
instance ToJSON RichTextEmoji where
  toJSON (CheckedRichTextEmoji fields style) = object $
    ["type" .= ("emoji" :: Text), "name" .= richTextEmojiName fields]
    <> optional "skin_tone" (richTextEmojiSkinTone fields)
    <> optional "style" style
    <> extensionPairs (richTextEmojiExtensions fields)
instance FromSlackJSON RichTextEmoji where
  fromSlackJSON value = do
    fields <- wireObject "emoji" value
    parsedName <- required "name" fields
    parsedSkinTone <- optionalField "skin_tone" fields
    parsedStyle <- optionalField "style" fields
    checkedRichTextEmoji (RichTextEmojiFields parsedName parsedSkinTone (remaining ["name", "skin_tone", "style"] fields)) parsedStyle
instance FromJSON RichTextEmoji where parseJSON = checkedParser
'''


def field_doc(t, f, enums):
    description = f['description']
    if f.get('required'):
        description += ' Required.'
    else:
        description += ' Optional; Nothing omits the field. Factory default: @' + default(t, f, enums) + '@.'
    if f.get('limits'):
        description += ' Shared limit: @' + f['limits'] + '@.'
    return description


def generate(model):
    roles = resolve(model)
    exports = ['packageVersion', 'specVersion']
    lines = []
    enums = {e['name']: e for e in model['enums']}
    for e in model['enums']:
        n = name(e['name'])
        exports.append(n + '(..)')
        cs = [(n + camel(c['wire']), c['wire']) for c in e['constants']]
        lines += ['-- | ' + e['description'], 'data ' + n + '\n  = ' + '\n  | '.join(c + ' -- ^ Slack wire value: @' + w + '@.' for c, w in cs) + '\n  deriving (Eq, Ord, Show, Enum, Bounded)', f'instance ToJSON {n} where']
        lines += [f'  toJSON {c} = String {string(w)}' for c, w in cs]
        lines += [f'instance FromSlackJSON {n} where', '  fromSlackJSON value = case value of']
        lines += [f'    String {string(w)} -> Right {c}' for c, w in cs]
        lines += ['    _ -> failure TypeMismatch [] "enum" "unknown enumeration value"', f'instance FromJSON {n} where parseJSON = checkedParser', '']
    for t in model['types']:
        if t['name'] == 'RichTextEmoji':
            exports += ['RichTextEmoji', 'RichTextEmojiFields(..)', 'richTextEmoji', 'buildRichTextEmoji', 'inspectRichTextEmoji', 'withRichTextEmojiStyle', 'richTextEmojiStyle']
            lines += emoji_source().splitlines()
            continue
        n = name(t['name']); factory = lower(n); fs = t['fields']; required = [f for f in fs if f.get('required')]
        # Preserve exported positional field records and patterns. The two new
        # keys travel through inspected extensions, checked at every rebuild.
        control = any(f['wire'] == 'disabled_reason' for f in fs)
        if n == 'TaskCardBlock':
            fs = [f for f in fs if f['wire'] not in {'icon', 'hide_title'}]
            exports += ['withTaskCardOptions', 'taskCardOptions', 'taskCardBlockIcon', 'taskCardBlockHideTitle']
        extended_style = n in {'RichTextLink', 'RichTextText'}
        if extended_style:
            # Retain positional records and the existing RichTextStyle field.
            fs = [dict(f, flags=[]) if f['kind']=='style' else f for f in fs]
            exports += ['with'+n+'ContentStyle', factory+'ContentStyle']
        if n == 'StaticSelectElement':
            fs = [f for f in fs if f['wire'] != 'show_search_input']
            exports += ['withStaticSelectElementShowSearchInput', 'staticSelectElementShowSearchInput']
        if control:
            fs = [f for f in fs if f['wire'] not in {'disabled', 'disabled_reason'}]
            exports += [factory+'Disabled', factory+'DisabledReason', 'with'+n+'Disabled']
        exports += [n, n+'Fields(..)', factory, 'build'+n, 'inspect'+n]
        lines += ['-- | ' + t['description'], '--', '-- <' + t['docUrl'] + '>']
        lines += ['-- ' + r for r in t['rules']]
        representation = (f'data {n} = Checked{n} {n}Fields (Maybe Bool) (Maybe PlainText)' if control
                          else f'newtype {n} = Checked{n} {n}Fields')
        pattern = f'Checked{n} fields' + (' _ _' if control else '')
        lines += [representation + ' deriving (Eq, Show)', f'-- | Editable construction input. Call \'build{n}\' before encoding.', f'data {n}Fields = {n}Fields']
        fielddecls = [(fieldname(t,f), native(f) if f.get('required') else 'Maybe ('+native(f)+')', field_doc(t, f, enums)) for f in fs]
        extension_doc = 'Unmodeled extension fields. Reserved and modeled keys are rejected.'
        if control:
            extension_doc = (f"Inspected fields retain the checked control state here for record compatibility. "
                             f"Use 'with{n}Disabled' to change it. Other modeled and reserved keys are rejected.")
        fielddecls.append((factory+'Extensions', 'Map Text Value', extension_doc))
        for i,(fn,typ,desc) in enumerate(fielddecls):
            lines += [('  { ' if i==0 else '  , ') + fn + ' :: ' + typ + ' -- ^ ' + desc]
        lines += ['  } deriving (Eq, Show)', f'-- | Start editable fields for {n}; required arguments follow the signature.', '-- Optional fields start absent except the explicit shared defaults; no block ID is invented.', f'-- Finish with \'build{n}\' to validate before JSON encoding.', f'{factory} :: ' + ' -> '.join([native(f) for f in required]+[n+'Fields'])]
        args = ['arg'+str(i) for i in range(len(required))]
        values = []
        for f in fs:
            values.append(args[required.index(f)] if f.get('required') else default(t,f,enums))
        values.append('Map.empty')
        lines += [factory+' '+ ' '.join(args) + ' = '+n+'Fields '+' '.join('('+v+')' for v in values),
                  f'-- | Inspect immutable construction fields. Rebuild edits with \'build{n}\' to revalidate.', f'inspect{n} :: {n} -> {n}Fields',f'inspect{n} ({pattern}) = fields',
                  f'-- | Validate fields, extensions and receiving context. Return structured errors or a checked {n}.', f'build{n} :: {n}Fields -> Result {n}',f'build{n} {"input" if control else "fields"} = do']
        if control:
            lines += [f'  let fields = input {{ {factory}Extensions = Map.filterWithKey (\\key val -> val /= Null || key `notElem` ["disabled", "disabled_reason"]) ({factory}Extensions input) }}']
        if extended_style:
            lines += [f'  _ <- {factory}ContentStyle fields']
        lines += [f'  checkExtensions {hslist([string(f["wire"]) for f in fs if not extended_style or f["wire"]!="style"] + ([string(t["discriminator"])] if "discriminator" in t else []))} ({factory}Extensions fields)']
        if control:
            lines += [f'  obj <- wireObject {string(t["wireType"])} (wire{n} fields)',
                      '  flag <- optionalField "disabled" obj',
                      '  reason <- optionalField "disabled_reason" obj']
        if n == 'TaskCardBlock':
            lines += ['  _ <- taskCardOptions fields']
        if n == 'StaticSelectElement':
            lines += ['  _ <- (optionalField "show_search_input" obj :: Result (Maybe Bool))']
        lines += [f'  validateFields {string(t["name"])} (wire{n} fields)',
                  '  pure (Checked' + n + ' fields' + (' flag reason' if control else '') + ')',
                  f'wire{n} :: {n}Fields -> Value',f'wire{n} fields = object $']
        pieces = ['['+string(t.get('discriminator','type'))+' .= ('+string(t['wireType'])+' :: Text)'+']'] if t['wireType'] else ['[]']
        for f in fs:
            value = fieldname(t,f)+' fields'
            if t['name']=='PlanBlock' and f['wire']=='tasks': value='map (stripTag . toJSON) ('+value+')'
            if t['name']=='TableBlock' and f['wire']=='column_settings': value='fmap (map (maybe (object []) toJSON)) ('+value+')'
            if f.get('required'): piece='['+string(f['wire'])+' .= ('+value+')]'
            else: piece='optional '+string(f['wire'])+' ('+value+')'
            pieces.append(piece)
        pieces.append('extensionPairs ('+factory+'Extensions fields)')
        if t['name'] == 'TaskCardBlock':
            position = lines.index('  pure (CheckedTaskCardBlock fields)')
            lines.insert(position, '  standaloneTask (wireTaskCardBlock fields)')
        lines += ['    '+ ' <> '.join(pieces),f'instance ToJSON {n} where toJSON ({pattern}) = wire{n} fields']
        if control:
            fields = {f['wire']: f for f in t['fields']}
            lines += ['-- | ' + field_doc(t, fields['disabled'], enums),
                      f'{factory}Disabled :: {n} -> Maybe Bool',
                      f'{factory}Disabled (Checked{n} _ flag _) = flag',
                      '-- | ' + field_doc(t, fields['disabled_reason'], enums),
                      f'{factory}DisabledReason :: {n} -> Maybe PlainText',
                      f'{factory}DisabledReason (Checked{n} _ _ reason) = reason',
                      '-- | Replace both settings. A reason requires Just True. Nothing removes a field.',
                      f'with{n}Disabled :: Maybe Bool -> Maybe PlainText -> {n} -> Result {n}',
                      f'with{n}Disabled flag reason (Checked{n} fields _ _) =',
                      f'  let ext = {factory}Extensions fields',
                      '      updated = Map.alter (const (toJSON <$> flag)) "disabled" $ Map.alter (const (toJSON <$> reason)) "disabled_reason" ext',
                      f'   in build{n} (fields {{ {factory}Extensions = updated }})']
        if extended_style:
            lines += [f'-- | Replace the style including underline, or clear it with Nothing.',
                      f'with{n}ContentStyle :: Maybe RichTextElementStyle -> {n}Fields -> {n}Fields',
                      f'with{n}ContentStyle value fields = fields {{ {factory}Style = Nothing, {factory}Extensions = Map.alter (const (toJSON <$> value)) "style" ({factory}Extensions fields) }}',
                      '-- | Read either style representation and reject conflicting input.',
                      f'{factory}ContentStyle :: {n}Fields -> Result (Maybe RichTextElementStyle)',
                      f'{factory}ContentStyle fields = case ({factory}Style fields, Map.lookup "style" ({factory}Extensions fields)) of',
                      '  (legacy, Nothing) -> pure (fromRichTextStyle <$> legacy)',
                      '  (Nothing, Just raw) -> Just <$> fromSlackJSON raw',
                      '  _ -> failure InvalidUsage [Field "style"] "extensions.reserved" "duplicate style"']
        if n == 'StaticSelectElement':
            lines += ['-- | Set search explicitly or restore the default with Nothing.',
                      'withStaticSelectElementShowSearchInput :: Maybe Bool -> StaticSelectElement -> Result StaticSelectElement',
                      'withStaticSelectElementShowSearchInput value menu =',
                      '  let fields = inspectStaticSelectElement menu',
                      '      updated = Map.alter (const (toJSON <$> value)) "show_search_input" (staticSelectElementExtensions fields)',
                      '   in buildStaticSelectElement (fields {staticSelectElementExtensions = updated})',
                      '-- | ' + field_doc(t, fields['show_search_input'], enums),
                      'staticSelectElementShowSearchInput :: StaticSelectElement -> Maybe Bool',
                      'staticSelectElementShowSearchInput menu = case Map.lookup "show_search_input" (staticSelectElementExtensions (inspectStaticSelectElement menu)) of',
                      '  Just (Bool value) -> Just value',
                      '  _ -> Nothing']
        if n == 'TaskCardBlock':
            fields = {f['wire']: f for f in t['fields']}
            lines += ['-- | Set the task icon and title visibility before building a standalone or plan task.',
                      'withTaskCardOptions :: Maybe SlackIcon -> Maybe Bool -> TaskCardBlockFields -> TaskCardBlockFields',
                      'withTaskCardOptions icon hidden fields = fields { taskCardBlockExtensions = updated }',
                      '  where updated = Map.alter (const (toJSON <$> icon)) "icon" $ Map.alter (const (toJSON <$> hidden)) "hide_title" (taskCardBlockExtensions fields)',
                      '-- | Check and read the task icon and title visibility.',
                      'taskCardOptions :: TaskCardBlockFields -> Result (Maybe SlackIcon, Maybe Bool)',
                      'taskCardOptions fields = do',
                      '  obj <- wireObject "task_card" (wireTaskCardBlock fields)',
                      '  (,) <$> optionalField "icon" obj <*> optionalField "hide_title" obj',
                      '-- | ' + field_doc(t, fields['icon'], enums),
                      'taskCardBlockIcon :: TaskCardBlockFields -> Result (Maybe SlackIcon)',
                      'taskCardBlockIcon = fmap fst . taskCardOptions',
                      '-- | ' + field_doc(t, fields['hide_title'], enums),
                      'taskCardBlockHideTitle :: TaskCardBlockFields -> Result (Maybe Bool)',
                      'taskCardBlockHideTitle = fmap snd . taskCardOptions']
        if t['name'] == 'TaskCardBlock':
            lines += ['instance FromSlackJSON TaskCardBlock where fromSlackJSON = decodeTaskCard buildTaskCardBlock',
                      'decodeTaskCard :: (TaskCardBlockFields -> Result a) -> Value -> Result a',
                      'decodeTaskCard constructor value = do']
        else:
            lines += [f'instance FromSlackJSON {n} where', '  fromSlackJSON value = do']
        reader = 'wireObject' if 'discriminator' not in t else 'taggedObject ' + string(t['discriminator'])
        lines += [f'    fields <- {reader} {string(t["wireType"])} value']
        if any(f['kind'] in {'int', 'long'} and f.get('limits') for f in fs):
            lines += [f'    checkIntegerBounds {string(t["name"])} (Object fields)']
        for f in fs:
            method = 'required' if f.get('required') else 'optionalField'
            expression = f'{method} {string(f["wire"])} fields'
            if f['kind'] in {'text','textList'} or f.get('coerce') == 'decimal_string':
                expression = f'{method} {string(f["wire"])} (coerceField {string(f["wire"])} {string(f.get("coerce","plain_text"))} fields)'
            if t['name']=='PlanBlock' and f['wire']=='tasks':
                expression = f'{method} "tasks" (restoreTasks fields)'
            if extended_style and f['kind']=='style':
                lines += ['    content <- optionalField "style" fields :: Result (Maybe RichTextElementStyle)']
                expression = 'case content >>= elementStyleUnderline of { Nothing -> optionalField "style" fields; Just _ -> pure Nothing }'
            lines += [f'    parsed{f["method"][:1].upper()+f["method"][1:]} <- {expression}']
        builder = 'constructor' if t['name'] == 'TaskCardBlock' else 'build'+n
        if extended_style:
            lines += [f'    let applyStyle = case content >>= elementStyleUnderline of {{ Nothing -> id; Just _ -> with{n}ContentStyle content }}']
            builder = builder + ' . applyStyle $'
        lines += [f'    {builder} ({n}Fields ' +' '.join('parsed'+f['method'][:1].upper()+f['method'][1:] for f in fs)+' (remaining '+hslist(string(f['wire']) for f in fs)+' fields))',
                  f'instance FromJSON {n} where parseJSON = checkedParser','']
    exports += ['PlanTask', 'buildPlanTask', 'inspectPlanTask']
    task_fields = next(t['fields'] for t in model['types'] if t['name'] == 'TaskCardBlock')
    lines += ['-- | A task in a plan. Unlike a standalone task card, it may be pending.',
              'newtype PlanTask = CheckedPlanTask TaskCardBlock deriving (Eq, Show)',
              '-- | Check a task for a plan, where pending is allowed. This value cannot enter the Block role.', 'buildPlanTask :: TaskCardBlockFields -> Result PlanTask',
              'buildPlanTask fields = do',
              '  checkExtensions '+hslist(string(f['wire']) for f in task_fields if f["wire"] not in {"icon", "hide_title"})+' (taskCardBlockExtensions fields)',
              '  _ <- taskCardOptions fields',
              '  validateFields "TaskCardBlock" (wireTaskCardBlock fields)',
              '  pure (CheckedPlanTask (CheckedTaskCardBlock fields))',
              '-- | Inspect a plan task; call buildPlanTask after editing its fields.', 'inspectPlanTask :: PlanTask -> TaskCardBlockFields',
              'inspectPlanTask (CheckedPlanTask task) = inspectTaskCardBlock task',
              'instance ToJSON PlanTask where toJSON (CheckedPlanTask task) = stripTag (toJSON task)',
              'instance FromSlackJSON PlanTask where fromSlackJSON = decodeTaskCard buildPlanTask . restoreTask',
              'instance FromJSON PlanTask where parseJSON = checkedParser', '']
    for role, members in roles.items():
        n=name(role); exports.append(n)
        lines += ['-- | Closed role: only checked members may enter this position.',f'data {n} = '+' | '.join(n+name(t['name'])+' '+name(t['name']) for t in members)+' deriving (Eq, Show)',f'instance ToJSON {n} where']
        lines += ['  toJSON ('+n+name(t['name'])+' value) = toJSON value' for t in members]
        lines += [f'instance FromSlackJSON {n} where','  fromSlackJSON value = do','    tag <- wireTag value' if 'discriminator' not in members[0] else '    tag <- wireObject "" value >>= required "citation_type" :: Result Text','    case tag of']
        for t in members:
            tn=name(t['name']); fn=lower(tn)+'As'+role
            check = role=='Block' and t['name']=='TaskCardBlock'
            lines += ['      '+string(t['wireType'])+' -> '+ ('fromSlackJSON value >>= '+fn if check else n+tn+' <$> fromSlackJSON value')]
        lines += ['      _ -> failure TypeMismatch [Field "type"] "role" "unsupported child type"',f'instance FromJSON {n} where parseJSON = checkedParser']
        for t in members:
            tn=name(t['name']); fn=lower(tn)+'As'+role; match='match'+n+tn
            exports += [fn,match]
            lines += [f'-- | Place a checked {tn} in the {n} role. The receiving parent retains its contextual validation.']
            if role=='Block' and t['name']=='TaskCardBlock':
                lines += [fn+' :: '+tn+' -> Result '+n,fn+' value = do','  standaloneTask (toJSON value)','  pure ('+n+tn+' value)']
            else: lines += [fn+' :: '+tn+' -> '+n,fn+' = '+n+tn]
            lines += [f'-- | Return the {tn} member when present, otherwise Nothing; no unchecked cast.', match+' :: '+n+' -> Maybe '+tn,match+' ('+n+tn+' value) = Just value']
            if len(members)>1: lines.append(match+' _ = Nothing')
        lines.append('')
    header = ['-- Generated by haskell/generator/generate.py. Edit the shared contract instead.', '-- | Native checked models, construction fields and closed role conversions.', 'module Slackblocks.Models', '  ( '+ '\n  , '.join(exports)+'\n  ) where',
              'import Data.Aeson (FromJSON(..), ToJSON(..), Value(..), object, (.=))','import Data.Map.Strict (Map)','import qualified Data.Map.Strict as Map',
              'import Data.Scientific (Scientific)','import Data.Text (Text)','import Slackblocks.Validation','import Slackblocks.Json (FromSlackJSON(..))','import Slackblocks.Internal.Wire',
              'import Slackblocks.Internal.Rules (validateFields, checkIntegerBounds, standaloneTask)','import Slackblocks.Style',
              '-- | Coordinated package version, distinct from the shared contract.', 'packageVersion :: Text', '-- | Shared Block Kit contract version implemented by this package.', 'specVersion :: Text','packageVersion = "4.0.2"', 'specVersion = '+string(json.loads((ROOT/'spec/manifest.json').read_text(encoding="utf-8"))['spec_version']),'']
    return '\n'.join(header+lines)+'\n'


def limits_flat(values, prefix=''):
    out=[]
    for k,v in values.items():
        key=prefix+'.'+k if prefix else k
        if isinstance(v,dict): out.extend(limits_flat(v,key))
        elif type(v) is int: out.append((key,v))
        else: raise ValueError('Non-integral limit '+key)
    return out


def schema(model, limits, vocab):
    lines=['-- Generated shared limits, vocabulary and local field constraints.', 'module Slackblocks.Internal.Schema (fieldConstraints, limits, icons, surfaceBlocks) where',
           'import Data.Text (Text)', 'fieldConstraints :: Text -> [(Text, Text, Text, [(Text, Integer)], [Text])]', 'fieldConstraints owner = case owner of']
    for t in model['types']:
        constraints=[]
        for f in t['fields']:
            prefix=f.get('limits','')
            if t['name'] in {'PlainText','MarkdownText'} and f['wire']=='text': prefix='text'
            bounds=limits
            if prefix:
                for part in prefix.split('.'): bounds=bounds[part]
                supported = {'min_length', 'max_length', 'min_items', 'max_items', 'min', 'max', 'exclusive_min', 'exclusive_max', 'item_max_length'}
                if any(type(v) is not int or k not in supported for k,v in bounds.items()): raise ValueError('Invalid bound '+prefix)
            else: bounds={}
            flags=f.get('flags',[])
            if bounds or flags:
                constraints.append('('+', '.join([string(f['wire']),string(f['kind']),string(prefix),hslist('('+string(k)+', '+str(v)+')' for k,v in bounds.items()),hslist(string(x) for x in flags)])+')')
        lines.append('  '+string(t['name'])+' -> '+hslist(constraints))
    lines += ['  _ -> []','limits :: [(Text, Integer)]','limits = '+hslist('('+string(k)+', '+str(v)+')' for k,v in limits_flat(limits)),
              'icons :: [Text]','icons = '+hslist(string(x) for x in vocab['slack_icon_names']), 'surfaceBlocks :: Text -> [Text]','surfaceBlocks surface = case surface of']
    lines += ['  '+string(k)+' -> '+hslist(string(v) for v in vs) for k,vs in vocab['surface_block_types'].items()]
    lines += ['  _ -> []']
    return '\n'.join(lines)+'\n'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    model=json.loads((ROOT/'spec/model.json').read_text(encoding="utf-8"));limits=json.loads((ROOT/'spec/limits.json').read_text(encoding="utf-8"));vocab=json.loads((ROOT/'spec/vocabulary.json').read_text(encoding="utf-8"))
    outputs={PACKAGE/'src/Slackblocks/Models.hs':generate(model),PACKAGE/'src/Slackblocks/Internal/Schema.hs':schema(model,limits,vocab)}
    for path in (PACKAGE/'src').rglob('*.hs'):
        if path not in outputs and path.read_text(encoding="utf-8").startswith(('-- Generated by haskell/generator/', '-- Generated shared limits')):
            raise SystemExit('Obsolete generated output: '+str(path))
    stale=[]
    version = subprocess.check_output(['ormolu', '--version'], text=True)
    if version.splitlines()[0] != 'ormolu 0.7.7.0':
        raise SystemExit('Generation requires ormolu 0.7.7.0')
    for path,value in outputs.items():
        value = subprocess.run(['ormolu', '--stdin-input-file', str(path)], input=value,
                               text=True, capture_output=True, check=True).stdout
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8")!=value: stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value, encoding="utf-8")
    if stale: raise SystemExit('Generated output differs: '+', '.join(stale))


if __name__=='__main__': main()
