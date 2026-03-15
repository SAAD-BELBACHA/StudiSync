# StudiSync

Open-source platform for students to share and find old exams and summaries.

**Privacy-first:** No accounts, no cookies, no IP tracking, no personal data stored.

## Features

- Upload PDFs (exams, summaries, exercises, solutions)
- Search & filter by university, degree program, professor, semester
- Anonymous upvoting via browser localStorage + SHA-256 hashing
- MIT licensed

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## Privacy

- Only document metadata is stored (title, university, program, semester, etc.)
- No user accounts, no login, no cookies
- Upvote tokens are hashed client-side (SHA-256) before being sent to the server — the raw token never leaves the browser
- No analytics, no external CDN dependencies

## Contributing

Pull requests welcome. Keep it simple and privacy-respecting.
