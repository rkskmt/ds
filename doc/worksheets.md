# Worksheets

A4 portrait, one or two pages, black and white. Text: `worksheets/<deck>.md`; output: `pdf/worksheet-<deck>.pdf`.

- **Lines and shapes only.** No color, gray fill or thin gray text that carries meaning: the sheets are copied in black and white.
- **The student decides something.** Every sheet has a step whose answer differs between students (where to draw the line, how heavy a miss is), followed by a comparison within the group.
- **Counting is shared.** A grid of 100 is cut by thick lines into four parts of 25; tables of alternatives have one row per person.
- **The arithmetic fits the paper**: differences and sums instead of squares and roots, a table of Gini values, rounded standard deviations. Values are printed as they are counted, so an answer does not depend on hidden digits.
- **The sample is drawn once, with a fixed seed** (`tools/make_data.py`) and never redrawn to get a nicer result. Take a surprise in it as material: day B of the bike sheet is the day a hurricane arrived.
- **A sheet can differ from student to student** (`copies:` in the header): `random-forest.md` prints 50 sheets with other days on each. Hand out one per person, not copies of the first.
- **Check the answers in [measured-log.md](measured-log.md)** after any change to the data.
- Problem statements follow the exam register of ai-lectures (命令形).
- Look at the PDF after building it: page count, wrapped table headers, overlapping marks.
