"""Engineering examples in the shared motion index reference the canonical frames."""
EXAMPLES = {
    "sidepanel": ("Sidebar", "narrow-chat"),
    "sidetabs": ("Editor tabs", "code-split"),
    "termdrawer": ("Checkout terminal", "code-terminal"),
    "send": ("First send", "chat-solo"),
    "stream": ("Streaming response", "chat-live"),
    "steps": ("Active work", "chat-restored"),
    "approval": ("Scope and consent", "chat-approval"),
    "question": ("Waiting for you", "crew-waiting"),
    "plan": ("Plan progress", "chat-plan"),
    "subagents": ("Worker handoff", "crew-handoff"),
    "composer": ("Queue and Stop", "chat-live"),
    "threadswitch": ("Return to a chat", "warm"),
    "toolcalls": ("Grouped evidence", "crew-activity"),
    "hunk": ("Diff", "work-diff"),
    "review": ("Verified result", "crew-verified"),
}


def example(key):
    title, target = EXAMPLES[key]
    note = "Use Replay and Reduce motion in the Engineering gallery."
    return key, title, note, f'<a href="engineer-designs.html#{target}">Open {title} in Engineering →</a>'
