# CRM schema

REST ids (used by notion.py) and MCP collection ids (used by the Notion connector in a local session).

| Database | REST id | MCP collection |
|---|---|---|
| Applications (deals) | 302c8067-6aca-4a20-a42a-aa3ac379a036 | collection://aeb23e2b-8685-49e7-a4fb-1c06f997a3a6 |
| Contacts | f2df3145-9909-47d2-849b-e43759124f07 | collection://a110f6a7-3593-40da-9388-a184a06f24f1 |
| Job Leads | 803d05a6-f253-496f-be48-ac744dbe0cdb | collection://f50b2974-8455-471b-8145-e843421b37a6 |
| Calls | 99e5d9fe-e0c4-4448-a7fe-b992b750a30a | collection://43c53be2-9b2b-4681-a337-5ac0f380ec63 |
| Requests | 42c5f51d-5366-8178-af51-dbc34aa6f3e7 | collection://42c5f51d-5366-81cd-90bd-000b722da802 |

Job Search page (dashboard): 4075f51d536681a387c5e02db9db6116. The databases live under "Data and
automation" (42a5f51d536681d5b066e1a666eb3b6e).

## Applications
Role (title), Company (select), Stage (status), Applied, Last activity, Next step date (dates),
Next step, Notes, Stalled reason, Contact, Resume, Cover letter (text), Source (select: Inbound,
Outbound, Warm intro), Referral (select: No person yet, Person found, Asked, Referred, Declined),
Posting URL (url), Contacts (relation), Lead (relation to Job Leads).
A Company the select does not have yet is added by writing it (Notion creates the option).

## Contacts
Name (title), Company, Title, Why reach out, Warm path, Suggested opener, Relationship (text), Type
(select: Hiring manager, Recruiter, Team member, Exec, Warm connector), Status (status: Suggested,
To contact, Reached out, Replied, Meeting set, Converted, Pass), Warmth (select: Hot, Warm, Cold),
Added by (select: Agent, Emmet), Email, LinkedIn, Last touch, Next touch, Application and Leads
(relations).
- Warmth: Hot = already talking to Emmet or has acted for him; Warm = a connection or an
  introduction, not yet engaged; Cold = no relationship. Set it on every new contact.
- Relationship: how Emmet knows the person, with dates and the source. Unknown: "how you met is
  not on file; add it". Never guess.

## Job Leads
Posting (title), Company (select), Industry (select), Role type (select), Status (status), Fit
(number 1-5), URL, Location, Remote (select: Remote, Hybrid, Onsite), Comp, Why it fits, Who to
contact, Referral route (text), Source (select), Found, Posted (dates), Referral contacts
(relation to Contacts), and a relation to Applications.
A lead with no person stays a lead. Once a person is found: Applications row at Drafting with Lead
and Contacts linked, lead Status = Applying. Marked Applied by Emmet: create the Applications row.

## Calls
Call (title: "<Company> - <interviewer>, <round>"), Date (datetime), Status (select: Upcoming,
Completed), Interviewer, Takeaway, Next step, Lesson, Writeup (text), Score (number), Grade
(select), Transcript (url), Application (relation). Upcoming rows never get Score, Grade or Lesson.

## Requests
Request (title), Type (select: Prep, Sync now, Pipeline review, Weekly update, Weekly prep, Fit check, Scan a
board, Draft a message, Other), Company, Details, Result (text), Status (status: New, Working,
Needs you, Done), Done at (date), Created.
