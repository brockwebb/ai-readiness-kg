# Run sheet: the readiness diagnostic, ten minutes

Before the room: open Terminal in the ai-readiness-kg folder, Chrome, Claude Desktop, SLIDES.pptx.
The run takes about seven minutes. Yesterday it took 6 minutes 54 seconds.

**0:00** Terminal. Paste this line, press Return, and leave it running:

    bash demo/2026-12-11/run_census.sh

Say: "This is the readiness diagnostic, running on census.gov now. The clock is on screen."

**0:30** Slide 1, the framework.
Say: "Three tracks, three levels each, the basics first. Every check has its place on this grid."

**2:30** One check by hand, in Chrome: the data page is in the site's list of pages.
1. Open https://www.census.gov/robots.txt
2. Find the first line that starts with SITEMAP (near the end). Open that address.
3. Say: "That is the site's list of pages. The check asks: is the data page on it? That is all it does. It is a published requirement."

**4:00** Terminal. It is still running: one line per page checked, at one request a second.
Chrome: open https://www.census.gov/ with developer tools on the Network tab (Option, Command, I). Point at the request count at the bottom.
Slide 2. Say: "One run asks for about three homepage visits' worth, spread over five minutes. The homepage asks for its files all at once, in under three seconds."

**6:00** Claude Desktop. Paste the three questions in QUESTIONS.md, one at a time.
Say: "Decision support: plain questions, answers from the record, with sources."

**9:00** Terminal: today's last table, the count and the time. Then slide 3.
Say: "Next: a standard decision report in a fixed format, the same every time."

## If something breaks

- The run stops or the network is down: open dry_run_output.txt. It is yesterday's run.
- Claude Desktop does not answer: hand out HANDOUT.pdf. It has the same three answers.
- The slides will not open: the handout has the same table.
