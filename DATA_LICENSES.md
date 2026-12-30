# Data and sources

## NSF Award Search

- **Source:** the NSF Award Search API, `https://api.nsf.gov/services/v1/awards.json`, documented at https://resources.research.gov/common/webapi/awardapisearch-v1.htm
- **Terms page read on 2026-12-31:** https://www.nsf.gov/funding/award-search
- **Terms:** "Award data posted on the NSF website, including award abstract text, is in the public domain and not subject to copyright. Publications and conference proceedings listed as resulting from an award are subject to copyright as indicated by the publisher." No publications are used.
- **Fetched:** 2026-12-31 with `scripts/fetch_data.py`: 9,099 awards from 2003 to 2025 under the four small business programme codes. One request at a time, with a pause after each.
- **Personal data:** the API also returns names, emails and phone numbers of investigators. The script drops these fields before it saves anything.
- **In this repo:** nine short summaries of past awards to eight companies, with titles and topics (`examples/companies.json`), word weights worked out from the awards (`examples/model.json`), and study results. The downloaded data is not included.

NSF has not reviewed or endorsed this project.
