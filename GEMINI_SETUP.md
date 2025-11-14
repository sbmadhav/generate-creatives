# Getting Your Google Gemini API Key

This guide will walk you through obtaining a Google Gemini API key for use with the creative automation pipeline.

## Prerequisites

- A Google account (Gmail account or Google Workspace account)
- Access to a web browser

## Step-by-Step Instructions

### Step 1: Visit Google AI Studio

1. Open your web browser and navigate to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. You can also access it directly at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

### Step 2: Sign In

1. Click the **"Sign in"** button if you're not already signed in
2. Use your Google account credentials to sign in
3. Accept any terms of service if prompted

### Step 3: Create an API Key

1. Once signed in, you'll see the API keys page
2. Click the **"Create API Key"** button (usually located at the top of the page)
3. You may be prompted to select a Google Cloud project:
   - If you have existing projects, select one from the dropdown
   - If you don't have a project, you can create a new one by clicking "Create API key in new project"
4. Your API key will be generated and displayed on the screen

### Step 4: Copy and Store Your API Key

1. **Important**: Copy your API key immediately - it will only be shown once
2. The API key will look something like: `AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz1234567`
3. Store it securely - you'll need it for the next step

### Step 5: Add API Key to Your Project

1. In your project root directory, locate or create a `.env` file
2. If you don't have a `.env` file, create one:
   ```bash
   touch .env
   ```
3. Open the `.env` file in a text editor
4. Add the following line (replace `your_api_key_here` with your actual API key):
   ```bash
   GEMINI_API_KEY=your_api_key_here
   ```
5. Save the file

### Step 6: Verify Setup

1. Make sure your `.env` file is in the project root directory
2. Ensure the `.env` file is listed in `.gitignore` to prevent committing your API key to version control
3. Test your setup by running the pipeline

## Security Best Practices

⚠️ **Important Security Notes:**

- **Never commit your API key to version control** - Always add `.env` to your `.gitignore` file
- **Don't share your API key publicly** - Treat it like a password
- **Regenerate your key if compromised** - If you suspect your key has been exposed, delete it and create a new one
- **Use environment variables** - Never hardcode API keys in your source code
- **Set usage limits** - Consider setting up usage quotas in Google Cloud Console to prevent unexpected charges

## Troubleshooting

### "API key not found" error

- Verify that your `.env` file is in the project root directory
- Check that the variable name is exactly `GEMINI_API_KEY` (case-sensitive)
- Ensure there are no extra spaces around the `=` sign
- Make sure you've saved the `.env` file after making changes

### "Invalid API key" error

- Verify you copied the entire API key correctly
- Check that there are no extra spaces or line breaks in your `.env` file
- Try regenerating a new API key if the issue persists

### API quota exceeded

- Free tier has usage limits
- Check your usage in [Google Cloud Console](https://console.cloud.google.com/)
- Consider upgrading to a paid plan if you need higher limits

## Additional Resources

- [Google AI Studio Documentation](https://ai.google.dev/docs)
- [Gemini API Documentation](https://ai.google.dev/api)
- [Google Cloud Console](https://console.cloud.google.com/) - For managing your API keys and quotas

## Need Help?

If you encounter issues:
1. Check the [Google AI Studio FAQ](https://ai.google.dev/docs)
2. Review the error messages in your terminal
3. Verify your API key is active in Google Cloud Console

