# Setting up Google login

CaseTrace works without this: people can use email and password. The automatic tests use a pretend Google answer, so **no one has tested a real Google login yet**: `TO BE FILLED BY THE TEAM`.

1. In the Google Cloud console, create a project.
2. Open **Google Auth Platform**, give the app a name and an email address, and choose **External**. While the app is in testing, add each team member as a test user.
3. Under **Clients**, create a client of the type **Web application**.
4. Add the **authorised redirect URI**. It must match exactly:

   | Where | Address |
   |---|---|
   | Development | `http://localhost:5173/accounts/google/login/callback/` |
   | Production | `https://<your address>/accounts/google/login/callback/` |

5. Add these lines to `.env`. Never commit this file.

   ```text
   GOOGLE_CLIENT_ID=<client id>
   GOOGLE_CLIENT_SECRET=<client secret>
   ```

6. Restart the server.

## Check it

| Do this | It should happen |
|---|---|
| Make an account with email and password, confirm it, then use Google with the same email | One account, and the password still works |
| Make an account but do not confirm it, then use Google with the same email | One account, and the password no longer works |
| Start with Google, then sign up with the same email | Still one account |

`backend/tests/test_core.py` checks the same three rules.

**Why a real form?** The button sends a form to `/_allauth/browser/v1/auth/provider/redirect`. The browser must leave our page and go to Google, and a background request (`fetch`) cannot do that.
