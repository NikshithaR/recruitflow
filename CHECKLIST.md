# AI Analysis Troubleshooting Checklist

If `safe_analyze_candidate` keeps returning `None`, check these 5 things in order:

1. **Environment Variable Check**: Verify `GEMINI_API_KEY` is set in your `.env` file and is valid. Use a test key if needed.
2. **Dependencies Check**: Ensure `google-generativeai` package is installed in your virtual environment (`pip install google-generativeai`).
3. **Network Connectivity**: Check your internet connection to ensure you can reach the Gemini API.
4. **API Quotas**: Check if you've exceeded your Gemini API quota (check Google AI Studio for usage limits).
5. **Prompt/Response Issues**: Look at logs for detailed errors - ensure Gemini is returning valid JSON without extra text.

## Testing the AI Analysis

Run the test script:
```bash
cd recruitflow
source .venv/bin/activate
python scripts/test_gemini.py
```
