## Summary
Describe the portfolio feature, lab enhancement, security gate improvement, or resume update.

## Verification Checklist
- [ ] `python -W error -m pytest tests projects/ai-resume-analyzer/test_analyze.py -v` passes
- [ ] `python scripts/build_resume.py --check` confirms 1-page ATS PDF
- [ ] Strict CSP HTML check (`index.html`, `projects.html`, `demo.html`, `resume.html`) passes
