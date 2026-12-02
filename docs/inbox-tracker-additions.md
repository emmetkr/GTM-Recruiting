# Inbox Tracker: text to paste into the routine (2026-12-02)

Claude did not edit the cloud routine itself, because its prompt holds the Notion token in plain
text and Claude does not re-enter tokens. Open the routine "Inbox Tracker" at claude.ai (Code >
Scheduled tasks), and paste the three blocks below into its prompt. Nothing here contains a secret.

## 1. In the "Database IDs" line, add
Calls 99e5d9fe-e0c4-4448-a7fe-b992b750a30a, Job Leads 803d05a6-f253-496f-be48-ac744dbe0cdb.

## 2. In "Applications properties", replace the Stage list and add three properties
Stage (status, in order: Drafting, Reached out, Applied, Screen, Interviewing, Offer, Stalled,
Accepted, Rejected, Withdrawn); Last activity (date); Stalled reason (rich_text); Lead (relation to
Job Leads).
Calls properties: Call (title); Date (date, with time when known); Interviewer, Takeaway, Next step,
Lesson (rich_text); Status (select: Upcoming, Completed); Application (relation).

## 3. Add to step 3, "Apply updates"
   - Whenever an email moves an Application (sent or received), set Last activity = the email date.
   - Interview invite or scheduling: also create a Calls row if none exists for that date and
     company (Call = "<Company> - <interviewer>, <round>", Date = the start time, Status =
     Upcoming, Interviewer, Application relation, Takeaway = where it is held and any rules in the
     invite). Never fill Score, Grade or Lesson.
   - Stalled: after the email pass, look at every Application in Reached out or Applied. If Last
     activity (or, when empty, Applied, or the last dated line in Notes) is 14 or more days before
     today, no reply from the company exists in Gmail since then, and Next step date is not in the
     future, set Stage = Stalled and write Stalled reason in one sentence: who went quiet, since
     which date, and whether a follow-up was ever sent. Append a dated line to Notes.
   - A Stalled row that gets a reply or an interview invite moves back to its real stage (this is
     the one case where a Stage may move), and Stalled reason is cleared.
   - When you create or update an Application for a role that has a Job Leads row (same company
     and title, or same URL), set the Application's Lead relation and the lead's Status to Applied
     (or Applying if nothing was submitted).

## 4. Add to the summary
(d) deals moved to Stalled today, with the reason.
