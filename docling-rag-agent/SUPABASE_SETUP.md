# Supabase Database Setup Guide

## Current Issue
The database connection is failing with DNS resolution error: `nodename nor servname provided, or not known`

This means the hostname `db.dqribozyjcgdxaeafhbu.supabase.co` cannot be resolved.

## Steps to Fix

### 1. Get Your Correct Supabase Connection String

1. Go to your Supabase dashboard: https://supabase.com/dashboard
2. Select your project: **STX_acoustics**
3. Go to **Project Settings** → **Database**
4. Find the **Connection String** section
5. Select **URI** tab (or "Connection Pooling" for better performance)
6. Copy the connection string - it should look like:
   ```
   postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:5432/postgres
   ```
   OR for direct connection:
   ```
   postgresql://postgres.dqribozyjcgdxaeafhbu:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres
   ```

### 2. Update Your .env File

Replace the `DATABASE_URL` in your `.env` file with the correct connection string from Supabase.

**Important:** Make sure to:
- Use the **Connection Pooler** URL (port 6543) for better performance
- Include `sslmode=require` at the end for security
- Replace `[YOUR-PASSWORD]` with your actual database password

Example format:
```bash
DATABASE_URL=postgresql://postgres.dqribozyjcgdxaeafhbu:[YOUR-PASSWORD]@aws-0-us-east-1.pooler.supabase.com:6543/postgres?sslmode=require
```

### 3. Verify Database Setup

Run the verification script:
```bash
uv run python verify_db_connection.py
```

### 4. Initialize Database Schema (if needed)

If your tables don't exist yet, run the schema setup in Supabase:

1. Go to Supabase Dashboard → **SQL Editor**
2. Copy the contents of `sql/schema.sql`
3. Paste and run it in the SQL Editor

### 5. Run the Ingestion

Once the connection is working:
```bash
uv run python ingest_acoustics_docs.py --verbose
```

## Common Issues

### Issue 1: Wrong Project Reference
The project reference in the URL might be incorrect. Double-check in your Supabase dashboard.

### Issue 2: Password Special Characters
If your password contains special characters, you need to URL-encode them:
- `@` becomes `%40`
- `#` becomes `%23`
- `$` becomes `%24`
- `%` becomes `%25`
- etc.

### Issue 3: Region Mismatch
Make sure the region in your connection string matches where your Supabase project is hosted.

### Issue 4: SSL Mode
Supabase requires SSL connections. Always include `?sslmode=require` at the end of your connection string.

## Alternative: Use Supabase Environment Variables

You can also use separate environment variables:

```bash
SUPABASE_URL=https://dqribozyjcgdxaeafhbu.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-role-key
DATABASE_URL=your-correct-connection-string
```

## Testing the Connection

After updating the `.env` file, test with:

```bash
uv run python -c "import asyncio; from utils.db_utils import test_connection, initialize_database; asyncio.run(initialize_database()); asyncio.run(test_connection())"
```

If you see "True", your connection is working!
