# Spec Delta

## MODIFIED Requirements

### Requirement: Default transcript
The default transcript SHALL include each user query and the assistant's visible text, in conversation order. The query SHALL be the inner text of each `user_query` element. When the typed text has no `user_query` element and no wrapper elements, that typed text SHALL be the query. It SHALL omit a conversation summary, Cursor command blocks, other injected context, timestamp markup, tool captions, system text, assistant reasoning, raw tool output, and Cursor agent follow-up prompts that are not typed by the user.

#### Scenario: Typed prompt beside injected context
- **WHEN** a user turn contains a query element and injected context
- **THEN** the default transcript includes the query text and omits the injected context

#### Scenario: Query inside markup
- **WHEN** a user turn's typed text wraps the query in a `user_query` element and also contains a timestamp element
- **THEN** the default transcript includes the inner query text and omits the tags and the timestamp element

#### Scenario: Plain prompt
- **WHEN** the typed text has no wrapper elements
- **THEN** that text is the User section

#### Scenario: Summary only
- **WHEN** a user message contains only a `conversation_summary` element
- **THEN** the default transcript has no User section for that message

#### Scenario: Tool call omitted
- **WHEN** the user exports without `--tools` and without `--verbose`, and a turn contains a tool call and a tool result
- **THEN** the transcript omits the caption and the raw result

#### Scenario: Agent follow-up prompt omitted
- **WHEN** a user message's only `user_query` is the Cursor task-result continuation that asks the agent to briefly inform the user about the task result
- **THEN** the default transcript has no User section for that message

#### Scenario: Real prompt kept beside follow-ups
- **WHEN** a transcript contains a typed user prompt and later contains that same Cursor task-result continuation as a `user_query`
- **THEN** the default transcript includes the typed prompt once and omits every task-result continuation User section

### Requirement: Agent stretch
Consecutive assistant messages, up to the next typed user prompt, SHALL appear under a single Agent heading in HTML and Markdown. A Cursor agent follow-up prompt that is omitted from the User section SHALL NOT end the current Agent stretch. A stretch with no visible assistant text and no visible tool captions SHALL produce no Agent heading.

#### Scenario: Several assistant messages
- **WHEN** two assistant messages occur before the next typed user prompt
- **THEN** the export contains one Agent heading covering both messages

#### Scenario: Next prompt starts a new stretch
- **WHEN** a typed user prompt follows an assistant message and another assistant message follows that prompt
- **THEN** the export contains two Agent headings

#### Scenario: Tools only
- **WHEN** an agent stretch contains only tool calls and the export does not show tool captions
- **THEN** the export has no Agent heading for that stretch

#### Scenario: Follow-up does not split the stretch
- **WHEN** an assistant message is followed by a Cursor task-result continuation `user_query` and then another assistant message
- **THEN** the export contains one Agent heading covering both assistant messages and no User section for the continuation

### Requirement: IDE title and time
An IDE row's title SHALL be the first line of its first user query that is not a Cursor agent follow-up prompt. An empty first line SHALL use the transcript id. The row's time SHALL be that JSONL file's modification time in the local timezone, in the same form as an agent chat.

#### Scenario: Query title
- **WHEN** the first user query's first line is non-empty
- **THEN** the row title is that line

#### Scenario: Empty query
- **WHEN** the transcript has no user query text
- **THEN** the row title is the transcript id

#### Scenario: File time
- **WHEN** an IDE transcript is listed
- **THEN** the row shows that JSONL file's modification time in the catalog's local time form

#### Scenario: Follow-up is not the title
- **WHEN** the first `user_query` is a Cursor task-result continuation and a later `user_query` has a non-empty first line
- **THEN** the row title is that later line
