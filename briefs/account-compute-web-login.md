# Compute access from Account

[Account #4](https://github.com/orbyn-dev/orbyn-account/pull/4) and
[Compute #43](https://github.com/orbyn-dev/orbyn-compute/pull/43) share this browser flow.

1. In [Compute Settings](../artifacts/compute-designs.html#compute-web-sign-in), choose **Sign in with Orbyn**. Show **Opening Account…** while navigating in the same tab. If temporary tab storage is unavailable, explain how to retry. On unregistered origins, offer only the [advanced connection](../artifacts/compute-designs.html#compute-web-dashboard).
2. Account completes sign-in and any required MFA or device approval. [Consent](../artifacts/account-designs.html#account-compute-consent) identifies the signed-in email, exact destination and 15-minute limit. **Cancel** returns to the registered dashboard without granting access. Invalid requests stay on Account. [Authorization errors](../artifacts/account-designs.html#account-compute-consent-retry) leave both actions available. If a memory-only key warning interrupts navigation, preserve the warning and allow another attempt.
3. Compute removes the callback fragment, checks state and exchanges the one-use code with the original PKCE verifier. Keep the access token in memory only. Reload or expiry requires fresh sign-in. Disconnect clears dashboard access and requests revocation without signing the user out of Account.
4. [Fleet](../artifacts/compute-designs.html#compute-web-readonly-fleet) and [Jobs](../artifacts/compute-designs.html#compute-web-readonly-jobs) show **Read only** and **Refresh**. Refresh the summary every five seconds. Keep the latest data visible during retries and announce failures. Job IDs expand shard details. Omit device identities, keys, logs and mutation controls. Wrap long IDs and attempt details on narrow screens.

## Engineering desktop

The [signed-in Account section](../artifacts/engineer-designs.html#acct-settings-compute) is optional and follows the existing Account gate. **Check status** requests one snapshot. Show only active node count, queued job count and recent job states. Do not poll. Clear results when the signed-in account changes.

## Confirming a device in Account, Planner and Compute

The shared [device journey v1](../artifacts/account-designs.html#trust-pending) uses fictional devices and codes. Follow the buttons to preview the alternatives.

- After password, required MFA and device proof, read the signed-in device. An [enrolled device](../artifacts/account-designs.html#trust-enrolled) skips confirmation. On a lost response, read again before retrying. Ignore replies for another session, account, device or environment.
- For a pending device, [Email an 8-digit code](../artifacts/account-designs.html#trust-code) can grant account access on supported servers. An older server may return [account status only](../artifacts/account-designs.html#trust-waiting). Only a fresh device read can confirm enrollment.
- [Email a link to Devices](../artifacts/account-designs.html#trust-link) opens a review in a trusted browser. The link grants no access. Allow retry if the list cannot be verified. Keep trusted Compute and CLI alternatives available.
- Choose **Approve** for a pending peer or **Connect encrypted data** for an enrolled peer. [Compare all six digits](../artifacts/account-designs.html#trust-compare) on both devices. [Cancel on mismatch](../artifacts/account-designs.html#trust-cancelled). A [signed pairing receipt](../artifacts/account-designs.html#trust-paired) confirms the exchange. Sync readiness requires keys and a successful read for the relevant data. Worker access requires separate consent.
