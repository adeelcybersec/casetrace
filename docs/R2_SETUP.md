# Setting up Cloudflare R2

CaseTrace works without this. Until it is done, files are kept in the folder `backend/media`. The automatic tests use a pretend R2, so **no one has tested a real bucket yet**: `TO BE FILLED BY THE TEAM`.

1. In the Cloudflare dashboard, open **R2** and create a bucket, for example `casetrace`. Leave public access **off**.
2. Choose **Manage API tokens**, then create a token with **Object Read & Write** for this bucket only. This is least privilege: the token cannot touch anything else.
3. Copy the two keys and the S3 address. Cloudflare shows the secret only once.
4. Add these lines to `.env`. Never commit this file.

   ```text
   STORAGE_BACKEND=r2
   R2_BUCKET=casetrace
   R2_ENDPOINT=https://<account id>.r2.cloudflarestorage.com
   R2_ACCESS_KEY_ID=<access key>
   R2_SECRET_ACCESS_KEY=<secret key>
   ```

5. Restart the server.

## Check it

1. Register an exhibit with a photo. The bucket should now hold `cases/<case id>/<file id>`, with no title and no name.
2. Open the exhibit. The photo should appear.
3. Copy a download link, wait more than 60 seconds and open it. R2 should refuse it.
4. Open the object's address without a link. R2 should refuse it.

**Changing storage later.** Files are not moved for you. Copy the `cases` folder to the bucket with the same names before you change `STORAGE_BACKEND`.

**The two checksum settings.** `evidence/storage.py` sets `request_checksum_calculation` and `response_checksum_validation` to `when_required`. Newer versions of boto3 otherwise add checksums that R2 may not accept. We lose nothing, because CaseTrace reads each file back and compares its SHA-256 itself.
