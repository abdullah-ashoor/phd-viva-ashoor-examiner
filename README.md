# PhD Viva - Ashoor Examiner

A Claude skill that acts as a rigorous external PhD examiner. It audits a thesis (any field) before the real viva.

## What it does
- **Golden-thread audit:** problem, gap, research questions, objectives, methods, results, conclusions, contributions; finds broken links and unsupported claims.
- **Numeric and cross-part consistency:** recomputes percentages, checks that the same value agrees across Abstract, Results and Conclusion, checks table/figure/equation cross-references.
- **Results logic and academic soundness:** baselines, repeated runs, sensitivity, validation, claims stronger than the evidence.
- **Reference audit:** list integrity (cited vs listed, duplicates, missing DOIs, recency); optional Crossref DOI check; if you supply the cited PDFs, flags sentences whose numbers are not found in the source.
- **Viva preparation:** thesis-specific questions and an interactive mock viva.
- Reports in `.md` and `.docx`.

## Install
1. Download this repository as ZIP (Code > Download ZIP), or the release file `phd-viva-ashoor-examiner.skill`.
2. In Claude: Settings > Skills (or Capabilities) > upload the `.skill` file (zip the folder `phd-viva-ashoor-examiner` and rename to `.skill` if needed). Availability depends on your plan/organisation.
3. Attach your thesis PDF and ask, e.g. "examine my thesis", "check my numbers", "check my references", "mock viva". Optionally upload your reference PDFs as a folder/zip.

## Requirements for the scripts
Python 3, poppler-utils (`pdftotext`, `pdftoppm`), pandoc.

## Important limits
- Script results are **candidates for a human to confirm**, not verdicts. PDF text extraction can garble tables and equations; the skill tells the examiner to check the rendered page.
- Claim-to-source checking works only if you provide the cited PDFs. Crossref lookup needs internet access.
- Numbered (IEEE-style) reference lists only for the automatic reference parser.
- Tested on one thesis so far. Its output is an opinion based on the supplied text, not a prediction of any real examiner panel.

## Licence
MIT. Author: Abdullah Ashoor Subih (UNITEN).

---

# بالعربي (ملخص)
مهارة لـ Claude تعمل كممتحن خارجي لرسالة الدكتوراه: تفحص ترابط الفصول، وتتحقق من اتساق الأرقام بين أجزاء الرسالة، وتقيّم منطق النتائج وكفايتها الأكاديمية، وتدقق المراجع (وإن رفعت ملفات المراجع تتحقق من دعمها للادعاءات)، وتجهّز أسئلة المناقشة ومناقشة تجريبية. نتائج السكربتات مرشحات للمراجعة البشرية وليست أحكاماً نهائية.
