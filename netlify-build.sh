#!/bin/sh
# Runs on Netlify before each deploy. Switches on Google reCAPTCHA for the forms
# when the SITE_RECAPTCHA_KEY and SITE_RECAPTCHA_SECRET settings exist in Netlify.
# Without them the site deploys as normal and the forms rely on the honeypot only.
set -e
cd public
if [ -n "$SITE_RECAPTCHA_KEY" ] && [ -n "$SITE_RECAPTCHA_SECRET" ]; then
  sed -i "s/__RECAPTCHA_SITE_KEY__/$SITE_RECAPTCHA_KEY/g" assets/site.js
  for f in book-us/index.html contact/index.html; do
    sed -i 's/data-recaptcha="pending"/data-netlify-recaptcha="true"/g' "$f"
  done
  echo "reCAPTCHA switched on for the booking and contact forms."
else
  echo "reCAPTCHA keys not set in Netlify yet, so forms use the honeypot only. See README."
fi
