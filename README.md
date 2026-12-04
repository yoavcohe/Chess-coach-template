# Chess Coach ♟️

Personal chess coaching with Chess.com, Stockfish and ChatGPT. No Chess.com password or local installation required.

## Setup (English)

1. Create a **private** repository from this template using **Use this template** (if unavailable, download ZIP and upload its contents to a new private repository, including the hidden .github folder).
2. In your new repository open Settings → Secrets and variables → Actions → Variables → New repository variable. Set `CHESS_USERNAME` to your Chess.com username. Optionally set `CHESS_TIMEZONE` to an IANA timezone (default Asia/Jerusalem).
3. Open Actions → Chess analysis → Run workflow → main. Enable workflows if prompted. If push fails, check Settings → Actions → General → Workflow permissions.
4. Wait for the first run; it analyzes the last 14 days and can take a while. Verify reports/latest.json exists.
5. Connect GitHub in ChatGPT, grant access to your private repository and paste the prompt in CHATGPT_PROMPT.md, replacing OWNER/REPO. Ask ChatGPT to run it daily at your preferred time, after the workflow.
   
## התקנה בעברית

1. צרו עותק פרטי באמצעות Use this template. אם הכפתור אינו זמין, הורידו ZIP והעלו את כל הקבצים כולל תיקיית .github למאגר פרטי חדש.
2. בהגדרות המאגר: Settings → Secrets and variables → Actions → Variables. צרו משתנה בשם CHESS_USERNAME עם שם המשתמש שלכם ב-Chess.com. אפשר להוסיף CHESS_TIMEZONE (ברירת מחדל Asia/Jerusalem).
3. תחת Actions בחרו Chess analysis ולחצו Run workflow בענף main.
4. המתינו לסיום ובדקו שנוצר reports/latest.json.
5. חברו את GitHub ל-ChatGPT, אפשרו גישה למאגר שלכם והעתיקו את הפרומפט מקובץ CHATGPT_PROMPT.md. החליפו OWNER/REPO בשם המאגר שלכם ובקשו דוח יומי בשעה הרצויה.

## Notes / הערות

Runs at 16:15 and 17:15 UTC daily; schedules may be delayed. Timezone variable affects report timestamps, not cron. For Israel these runs are 18:15/19:15 in winter and 19:15/20:15 in summer. Initial backfill may take up to the workflow timeout; GitHub quotas and ChatGPT feature availability apply. Reports contain public game data and personal analysis; keep your copy private. Cache is separated by username. Only completed standard chess games are analyzed. Stockfish depth 13 is not official Chess.com accuracy. Do not use engine assistance during ongoing games. No OpenAI API key needed; ChatGPT generates the narrative separately.
