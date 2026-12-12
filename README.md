# Samajh Finance — deployment

1. Upload the extracted files to the root of a new GitHub repository (private is fine). Do not upload your API key, course documents or video.
2. On https://dashboard.render.com/ choose New > Web Service and connect the repository.
3. Select Python, build command `pip install -r requirements.txt`, start command `python server.py`. Choose an always-on instance if possible to avoid reviewer cold starts. The service uses Render's PORT environment variable automatically.
4. Under Environment Variables, add OPENAI_API_KEY (your project key) and SAMAJH_MODEL (gpt-5.4-mini, or another compatible model accessible to your API project). Enable API billing first. Never put the key in GitHub, JavaScript or Google Drive.
5. Deploy and open the public HTTPS link. Test from an incognito browser: select a sample, confirm consent, click Explain and check. Make sure the source says Live AI and the explanation is correct. Try a custom fictional message in a different language. If an API error occurs, fix it before submitting. Keep the host and API credits active until grading is complete.

The demo is public and has basic in-memory request/concurrency caps (120 requests/hour, 300/day, reset on restart). For billing protection use a separate project key, monitor usage, configure provider rate limits and revoke the key after grading. Budget alerts are not necessarily hard spending caps. Do not paste real banking messages. The service does not verify sender authenticity, conduct transactions or retain message text in the app.

The online version defaults to Live AI for both example and custom messages. Example library is a clearly labelled backup. The server uses the original structured prompt and validation. The `03_Test_Cases.csv` contains fictional example inputs. No claim of live deployment or independent model accuracy is made by these source files alone.
