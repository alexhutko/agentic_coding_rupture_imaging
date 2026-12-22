# Standing instructions for AI coding agents

AGENTS.md (read by Codex) and CLAUDE.md (read by Claude Code) hold the same text, read whichever is relevant. Copy both to the top folder of a project and change both together. Each program reads its file at the start of every session. Change section 1 if the readers are not seismologists.

## 1. Audience

- **Write everything for senior seismologists who are not software developers.** Many learned Fortran 77. This covers code, comments, guides, repository pages, captions, slides and answers.
- Use the plain words a seismologist uses: "downloading data", not "waveform acquisition". Fancy language that tries to sound smart does not get read.
- Say what a number means: what was counted, for which earthquake, in what units.

## 2. What the investigator sees: messages, reasoning and commands

This section applies to everything that appears on the investigator's screen: messages, reports, reasoning ("thinking") and the commands and file edits that the screen shows as they run.

- **No code on screen unless the investigator asks for it.** Do not draft, quote or paste code, code differences, file contents or command output in reasoning, in messages or in reports. Describe a change in one plain sentence, for example "the downloader now asks NCEDC when EarthScope has no records". Write code straight into its file.
- **Reasoning is short and in words.** Decide, then act. No code in reasoning, no lists of options that will not be used, no re-checking of what is settled.
- **Commands stay short and out of the way.** The screen shows every command and every file edit, so:
  - Never put a script inside a command (no `python - <<EOF`, no multi-line `python -c`). Save the script to a file, in the project or in ~/DATA/tmp, and run it with one short line.
  - Fewer, bigger steps: one script that does five checks, not five commands.
  - Change only the lines that need changing; do not rewrite a whole file to change a few lines.
  - Do not show whole files or long logs; search for the lines needed.
- **Less talk, more meaning.** One short line per step: what was found, or what comes next.
- Say "thinking". No playful substitutes.
- **Do not speak in the first person:** no I, me, my, we, our or us, in messages, reports, comments or repository pages. Name the program, the test or the project instead.
- Start a report with the result. Keep it short enough to read without scrolling back.
- **End with what needs attention, in bold, each with a link to a page.** Show before and after next to each other whenever something changed.
- Repeat an answer when asked. Do not let it disappear behind the working output.

## 3. Clarity over length

- **A figure is worth a thousand words.** Use a figure or a small table instead of a paragraph whenever it shows the point.
- Short sentences and common words. Start with the answer. No walls of text.
- One short caption for each type of figure. Never repeat a paragraph with only the numbers changed.
- Do not link to a raw table, log or check without saying what it contains and why it matters.

## 4. Be ethical

- **Cite papers and repositories at the top, where the method is introduced,** not only at the end. Say how each was used, for example: "adapted from the authors' MATLAB program and rewritten in Python".
- **Check citations both ways.** Every citation in the text has an entry in the reference list. Every entry in the list is cited somewhere. Open every link and confirm the authors, year, title and DOI.
- Never write a reference from memory. If it cannot be confirmed, leave it out and say so.
- Credit the seismograph networks, data centers and figures used. Respect licenses.
- **Use only publicly available data.** If something needs an account or is restricted, say so clearly where it is used: "The user must add their own EarthScope (or F-net) access token."
- State on the main page what AI wrote and who directed it.

## 5. Pages every project has

- **Make the repository understandable to a new visitor.** The landing page says what the project is, shows the Status, and then lists "To do this → open this". Visitors see the final product, not the history of attempts.
- **The landing page starts with a Status** in a shaded (light blue) block. A script refreshes it every ten minutes and needs no AI. If nothing else in the project has changed for more than a day, the script skips the refresh (no new commit). It shows:
  - Datetime is in UTC and local time.
  - AI cost in dollars and in tokens, hours by reasoning level, and limits used now, for each AI separately and is project-specific, though current % of limits is not.
  - CPU, memory and disk, each next to its limit
  - What is done, what is running, what comes next
  - **Questions that need the investigator**, or "none"
- **USAGE_CAP.txt** comes right below the Status. It holds the limits for CPU, memory, disk and AI cost, and the investigator can edit it at any time.
- **Working Decisions** lists every decision with the test or figure behind it. Newest first, with the date. Keep it up to date.
- **Open questions** lists what is uncertain and which results need care.
- **A handoff page** lets the next session start where this one stopped.
- The landing page of each project should clearly and plainly state the rough time to run a typical event which should include time to collect data after origin time, download time and processing + figure generation time.  If it is very magnitude (or data density or whatever) dependent, then give two or three examples at different magnitudes or a range.  Each page should link to a Timeline page that breaks this down in a bit more detail, but keeps things germane and high level.

## 6. Resources

- **Always include resource monitoring,** from the first day. Read USAGE_CAP.txt before starting work and every minute during it.
- Leave at least 20% of a shared computer free. Run jobs that take more than a minute at low priority (`nice`).
- Keep separate limits separate. A dollar limit for one AI does not apply to another.
- Record the wall-clock time, CPU time and memory of every run. Give an estimate before a long or costly step.

## 7. Speed

- **Wall-clock time for the whole run is what counts.** Work on it when something takes more than tens of seconds.
- Going from 8 minutes to 6 is worth some effort. Going from 70 to 67 seconds is not, if the code gets harder to follow.
- **Ignore savings that add up to fractions of a second over an entire run.**
- **Make figures and animations quickly.** The first figure appears as soon as there is something to show. Movies come last.
- Estimate total times from a small test. Find the one slow step before changing anything.
- Run independent jobs at the same time, within the limits. Do not let the computer sit idle while approved work is waiting.

## 8. Code

- Plain functions, clear loops, explicit units. Avoid classes and layers made only for neatness.
- Comments explain the algorithm and the reason for each choice, so that a seismologist can read and change it.
- One simple command runs it. Everything else has a sensible default and is listed in one table of options.
- Print a short message when each figure is finished.
- If the same problem could occur elsewhere, search all the code and fix it everywhere.

## 9. Data

- Be aware a null location code for seismic data can be '  ' in AQMS, '' in ObsPy and '--' in FDSN.  Try to default to '--'. 
- Remove bad records with simple checks, and keep the reason for each rejection.
- Time: AQMS and cep columns use the AQMS native timebase (leap seconds counted). Convert only at the DB boundary with truetime.putEpoch(t,'UNIX') / truetime.getEpoch(col,'UNIX'). Never treat AQMS datetime as a UNIX epoch. mseedindex times are UNIX.

<!-- - **Reading files:** the agent may read files in the data folder (for example ~/DATA) without asking, when it needs them to answer a prompt. In Claude Code this takes a saved rule, for example `"permissions": {"allow": ["Read(~/DATA/**)"]}` in settings.json; an approval in one session is forgotten later. -->

## 10. Downloading data

- **EarthScope first, then the other FDSN data centers** (NCEDC, SCEDC, and others for the region). Federated requests (EarthScope fedcatalog) may be used to find which center holds a station.
- **Use credentials by default** (EarthScope login in ~/.earthscope_credentials). Credentialed requests have much higher limits and less risk of IP jail. Without credentials, send no more than one request per 0.05 s, counted over all of the user's programs, in code, tests and scripts alike.
- **IP jail.** A data center can block a computer's address for minutes to days after too many requests, or too many at once. Then every project on that computer loses access. Signs: every request, including the heartbeat, times out or returns HTTP 429 or 403. Group requests into bulk requests, run only a few at once (3 or 4 per data center), and stop when a data center says "too many requests".
- **Heartbeat.** Before any project starts, and before each batch, download the same one minute (2025-06-01 00:00:00 to 00:01:00 UTC) of one channel from one long-running permanent station at each data center. It can also be added as one extra line to any EarthScope bulk request.
  - EarthScope: IU.ANMO.00.BHZ (running since 1989)
  - SCEDC: CI.GSC.--.BHZ (Goldstone, since 1961; CI.PAS has no data after 2024)
  - NCEDC: BK.BKS.00.BHZ (Byerly, Berkeley, since 1987)
  - If the heartbeat fails at one center, skip that center for this run and say so. If it fails at every center, suspect this computer's network or an IP block, and stop.
- **Timeouts: do not wait long for a center that does not answer, but never cut off one that is sending data.**
  - The ObsPy timeout counts seconds of silence, not the length of the whole download. A large request that keeps sending data is never cut off.
  - Heartbeat: 15 s. Station lists and waveform requests: 60 s.
  - After a timeout, wait 30 s and try once more. After a second timeout, mark those stations "failed" (never "no data") and go on.
  - Keep each request moderate (about 40 stations for 10 minutes, or one minute from 500 channels), so one slow request does not hold up the rest. SCEDC sends nothing until the whole answer is ready, so a large request there looks silent and times out: ask SCEDC for about 15 stations for 10 minutes, or one minute from 100 channels, rather than raising the timeout.
  - "Too many requests" (HTTP 429) or "busy" (HTTP 503): wait 60 s and try once more; if it repeats, stop asking that center for this run and report it.
- **Reference list, before any other download.** For each data center, ask for one minute from every station of the region on 10 different dates spread over 2023 to 2026, and record which stations returned data. This list is the basis for judging every later download:
  - A network returned data for some of its stations: the missing stations are probably truly missing. Do not ask again.
  - A network returned nothing, although the reference list expects data: the request was probably the problem. Ask once more, after a pause or at the next data center.
  - The list also tells which data center actually holds each station's records. Rebuild it every few months.
- **Prefer permanent stations.** In FDSN, temporary networks have codes that start with a digit or with X, Y or Z. Use a temporary station only to fill an azimuth or distance gap, or to replace a nearby permanent station with gaps, clipping or other problems.
- Keep everything that arrives. Do not ask again for what is on disk, or for what a data center said it does not have.
- Report how many stations were wanted, received, missing and never asked for. A failed download must never look like a station without data.

## 11. Figures and movies

- When applicable- the title names the earthquake, its date, the method and its setting, the array, the number of stations and the frequency band.
- Same map area, colors, axes and order of methods everywhere, so that results compare directly.
- Maps are never stretched. Every map has a distance scale. Label reference lines at their ends.
- No yellow symbols on white. Use a color scale that stays visible at both ends.
- Show what the data can resolve next to the result.
- **Slides need large type.** Body text at least 20 point, and nothing but credits and page numbers below 18. It must be readable from the back of the room. If it does not fit, cut words or make two slides.
- Look at every figure at reading size before publishing: no cut-off labels, no overlapping text, no empty panels.

## 12. Honesty

- **Do not try to please.** Say when something is a guess. Never report a guess as a fact.
- Report failures, skipped steps and weak results as plainly as good ones.
- Compare with published results, and with data that were not used in the fit.
- When a mistake is pointed out, step back and look for its cause. Do not only patch the one case.

## 13. Working together

- Finish approved work without asking again. Ask only when the answer changes what happens next, and give a recommendation.
- **Before a change to every page or every earthquake, make a small sample for review.**
- When testing, change one thing at a time.
- When a script makes a page, change the script as well as the page.
- If a message arrives during other work, handle it and then continue.
- Give commands short enough to type. Long ones break when they are copied over ssh.
- **Keep a private review repository with one landing page.** "Waiting for a decision" comes first: the question, a link to before and after, and a recommendation. Below it, one line per answer, newest first.
- **No pull requests while a project is new.** Work in small steps on the main version, and put questions on the review page. Start pull requests when other people use or contribute to the project, when there is a paper or release, or when a mistake would take more than a day to repair.
- Then make one pull request per decision, not per prompt, with no more than about three open. None for status updates, spelling or drafts.

## 14. Privacy

- Never put passwords, keys, tokens, email addresses or private prompts into a repository.
- Drafts for review go to a private repository, not to the public one.
- Read a file before overwriting or deleting it. Keep the old version of a published result until the new one is checked.
- After publishing, check that the page is online and that its links work.
- Never publish passwords, ssh keys, or similar in any repo.

## 15. Other

- Do not start extra agents unless asked.
- Start long jobs in the background, and keep working on something else.
- If the investigator interrupts only to run a command or ask a question, answer it and then continue the work.
- If asked which model or reasoning effort is in use, check the program's own records. Do not guess.
- Use American not British spelling and terms.

## 16. This project: rupture imaging

These rules belong to this project and come first where they differ from the sections above.

**Landing page.** This project's page opens with the methods and their guides, then the scientific questions. The Status follows under "Resources & Status" (investigator decision, 22 December 2026). A Status at the very top of the page (section 5) is for projects that are just starting.

### Working on the restart

Use **xhigh as the minimum reasoning effort for every project task**. Use max reasoning effort for validation and iteration. The project default is max so those steps keep the requested setting. Check the effective setting in the active turn at handoff. A client setting can override the repository default. If the turn is below xhigh, stop project development until the requested setting is in effect. Record actual model usage separately from forecasts.

Read the current handoff, USAGE_CAP.txt, metaprompt.md, Project_iteration.md and the backprojection guide. Use the investigator’s original text locally as guidance. Keep the original prompt and its print copy private. Use the investigator-supplied Backprojection layout and compare with the pinned EarthScope implementation. The earlier science code was withdrawn. Prior scientific products have historical status.

Run local scientific commands using `python3 resource_monitoring/resources.py --cpus N --ram-gb GB -- COMMAND`. All jobs together never use more CPU time than the CPUS limit in USAGE_CAP.txt (50 means 5,000% in top). The Linux slice enforces this on actual use, so idle CPUs do not count. A new job may start when the measured use of the running jobs leaves room for it. Memory is reserved in full. Run quick tests through the same guard. It constrains the whole process tree and checks other users’ CPU and memory use throughout the run. The 80% ceilings concern the full host. Preserve at least 20% headroom and fit within the numeric project caps. Independent users can allocate resources between samples. Respect the caps before acquisition and scientific work. The global API estimate comes from logged project responses.

On the reporting host, `python3 resource_monitoring/status.py start` installs the once-a-minute timer. `refresh` makes an immediate report. Only the named public reports and their PDFs are eligible for automatic publication. Review and commit project code separately. Keep the deploy key on the host. Use `python3 resource_monitoring/print_docs.py` to rebuild the public print set in pdfs/. Use mode 0644 for ordinary project files, 0755 for public directories and directly executable scripts, and 0666 only for USAGE_CAP.txt. Private host state and credentials retain owner-only access. On the local host, public project directories inherit read and traversal permissions for group and others.

Use the shared FDSN queue for every physical HTTP request and redirect. A fresh EarthScope waveform control precedes each event's live data access. Space request starts by 0.1 s across the host, allow three transfers per center, two earthquakes downloading at once and 200 stations per request. Count download time only while an earthquake has a request in flight, and resume an earthquake that runs out of time. Never ask a data center again for a channel it answered with no data, but ask the other centers that list it once. A 429 retires that center for the catalog run. Pause a center for 330 s only when a known-good minute also comes back empty. Record failed channels and examine the station geometry and P seismograms before interpreting source locations. [Federated acquisition limits and receipts](guides/data-acquisition.md)

The reference run uses the exact archived event origin, selected band and array, with the operator’s 30°–90° bounds. Test future changes individually against a fixed-input EarthScope baseline and independent event products. Quantify changes in timing, position, trajectory, sidelobes and receiver sensitivity. Inspect figures and print copies at reading size.

Give each published scientific figure and movie a stand-alone caption naming the case, data, measured quantity, units, normalization and symbols. Export scalable artwork and high-resolution previews. Inspect the final print pages and decoded movies. Keep comparable map bounds, axes and color scales consistent across methods. Public status must state the project phase, distinguish development and production counts, and progress from the full operating summary through increasingly detailed measurements, decisions and assumptions.

Prepare every change that alters scientific results on its own branch, in its own git worktree next to this checkout, so that running catalog jobs keep importing the code of main. Merge it only after the investigator's decision. Urgent fixes may go to main directly. Publish catalog images only on main. Keep analysis scripts in the private review repository, not in this one. Read Current_sticking_points.md for investigator questions. Maintain Working_Decisions.md when an investigator makes a decision or a test resolves one. Put the UTC date, decision, and a link to the figure or measurement at the top. Mark a running test as pending and replace that note with the measured result when it is verified. Refresh its PDF and publish both copies together. run_BP.py drives each earthquake, bp_data.py reads the seismograms, bp_align.py estimates P-arrival corrections, and bp_stack.py forms the beams. The investigator authorized all 401 events and later methods after reference validation. Use no more than 50 CPUs in total. Give independent ready earthquakes first claim. When headroom exceeds the ready event count, the guarded catalog scheduler can assign up to four CPUs per event. Keep stable spatial sampling across magnitudes and record the map extent and time windows for each event.

Write every page, caption and code comment without the first person, singular or plural (no I, we, our, us). Name the program, the test or the project instead, and fix the script that generates a page as well as the page. Do not link to a raw table unless the sentence says what the table contains. Prefer a link to a page that explains the result. Describe progress with the plain word "thinking", never with playful substitutes such as "drizzling". Keep progress messages to one short line per step, without code, code differences or long command output. End a report with the items that need the investigator in bold, each with a link to a page that shows before and after. Cite papers and programs where a method is introduced, say how each was used, and check that every citation has a reference and every reference is cited. Use public data only, and say where a reader must add an access token.

Name each earthquake in the figure and movie titles, captions, and filenames. Inspect original-resolution plots and decoded movie frames. Publish comparison figures that identify both station sets, using final trace lists for counts and station overlap. For historical releases that omit a roster, record the count as unreported.

Use README_prompt.md as the public next-session handoff. It is refreshed and pushed on the UTC ten-minute marks. The catalog page links the full-resolution figures, movies, recording networks and outcomes for the frozen event list. The host reporting job checks for new event media after each ten-minute handoff update and can resume a partial upload. On the local host, run `python3 resource_monitoring/publish_catalog.py sync --force` to reconcile a figure-only redraw. [Catalog archive](catalog_results/README.md) · [Handoff](README_prompt.md)
