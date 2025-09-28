# Vercel Deployment Guide

## Prerequisites
1. Install Vercel CLI: `npm i -g vercel`
2. Have a Vercel account
3. Have a PostgreSQL database (for production)

## Deployment Steps

### 1. Install Vercel CLI
```bash
npm i -g vercel
```

### 2. Login to Vercel
```bash
vercel login
```

### 3. Deploy
```bash
vercel
```

### 4. Set Environment Variables
In your Vercel dashboard, go to your project settings and add:

```
DATABASE_URL=postgresql://username:password@host:port/database
SESSION_SECRET=your-secret-key-here
UPLOAD_FOLDER=/tmp/uploads
```

### 5. Add PostgreSQL Database
- Go to Vercel dashboard
- Add a PostgreSQL database
- Copy the connection string to `DATABASE_URL`

## Important Notes

### File Upload Limitations
- Vercel has limitations with file storage
- Files are stored in `/tmp` which is temporary
- Consider using cloud storage (AWS S3, Cloudinary) for production

### Database
- SQLite won't work on Vercel
- Use PostgreSQL for production
- The app will automatically create tables on first run

### Dependencies
- All Python dependencies are in `requirements.txt`
- Vercel will automatically install them

## Troubleshooting

### 404 Error
- Make sure `vercel.json` is in the root directory
- Check that `main.py` exports `application = app`
- Verify the build logs in Vercel dashboard

### Database Connection
- Ensure `DATABASE_URL` is set correctly
- Check that the database is accessible from Vercel

### File Upload Issues
- Files are stored in `/tmp` (temporary)
- Consider implementing cloud storage for production

## Alternative: Use Cloud Storage

For production, consider replacing file uploads with cloud storage:

1. **Cloudinary**: For image processing and storage
2. **AWS S3**: For general file storage
3. **Base64**: Encode images directly in the database

## Testing Locally

Before deploying, test with Vercel CLI:
```bash
vercel dev
```

This runs your app locally with Vercel's environment.
