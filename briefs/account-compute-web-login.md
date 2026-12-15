# Compute access from Account

[Account #4](https://github.com/orbyn-dev/orbyn-account/pull/4) and
[Compute #43](https://github.com/orbyn-dev/orbyn-compute/pull/43) share this browser flow.

1. In [Compute Settings](../artifacts/compute-designs.html#compute-web-sign-in), choose **Sign in with Orbyn**. Show **Opening Account…** while navigating in the same tab. If temporary tab storage is unavailable, explain how to retry. On unregistered origins, offer only the [advanced connection](../artifacts/compute-designs.html#compute-web-dashboard).
2. Account completes sign-in and any required MFA or device approval. [Consent](../artifacts/account-designs.html#account-compute-consent) identifies the signed-in email, exact destination and 15-minute limit. **Cancel** returns to the registered dashboard without granting access. Invalid requests stay on Account. [Authorization errors](../artifacts/account-designs.html#account-compute-consent-retry) leave both actions available. If a memory-only key warning interrupts navigation, preserve the warning and allow another attempt.
3. Compute removes the callback fragment, checks state and exchanges the one-use code with the original PKCE verifier. Keep the access token in memory only. Reload or expiry requires fresh sign-in. Disconnect clears dashboard access and requests revocation without signing the user out of Account.
4. [Fleet](../artifacts/compute-designs.html#compute-web-readonly-fleet) and [Jobs](../artifacts/compute-designs.html#compute-web-readonly-jobs) show **Read only** and **Refresh**. Refresh the summary every five seconds. Keep the latest data visible during retries and announce failures. Job IDs expand shard details. Omit device identities, keys, logs and mutation controls. Wrap long IDs and attempt details on narrow screens.

## Engineering desktop

The [signed-in Account section](../artifacts/engineer-designs.html#acct-settings-compute) is optional and follows the existing Account gate. **Check status** requests one snapshot. Show only active node count, queued job count and recent job states. Do not poll. Clear results when the signed-in account changes.

## First sign-in on Compute Desktop

[Compute #45](https://github.com/orbyn-dev/orbyn-compute/pull/45) points to **Devices → Approve** in the original signup browser profile. Keep the trusted Compute and CLI alternatives visible. When a code appears, compare all six digits before confirming on both screens.
[Account #6](https://github.com/orbyn-dev/orbyn-account/pull/6) explains why a pending browser cannot approve devices. If a trusted browser cannot verify the device list, show **Retry verification** and withhold approval until verification succeeds.

## Email options on a pending device

- **Email a link to Devices** opens the requested device in Orbyn Account. A trusted browser still checks the device and compares the six digits. Opening a link never confirms a device.
- **Email an 8-digit code** shows the account address and number of trusted devices. Explain that encrypted data stays locked. Keep the code separate from the six-digit approval comparison.
- Keep the trusted-device and CLI paths available. Show a resend countdown, provide retry guidance and clear temporary details when the session changes.
