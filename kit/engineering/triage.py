"""The same work queue stays mounted while its detail changes."""


def triage(key, queue, title, content, link):
    reviews = queue == "work-reviews"
    noun = "pull requests" if reviews else "issues"
    rows = [("84", "Keep notification preferences", "Grace"), ("82", "Retry sync", "Kai")] if reviews else [
        ("29", "Reset on restart", "Grace"), ("27", "Missing icon", "Kai")]
    loading = key.endswith("-loading")
    index = int(loading or key.endswith("-next") or key == "work-review-failed")
    number, name, author = rows[index]
    tabs = ''.join(f'<button aria-pressed="{str(i == 0).lower()}">{label}</button>' for i, label in enumerate(
        ["Open", "Merged", "Closed", "All"] if reviews else ["Open", "Closed", "All"]))
    items = ''.join(
        f'<a href="#{queue + "-next" if i else queue}" aria-current="{str(i == index).lower()}">'
        f'<b>{label}</b><small>#{num} · {person} · {i + 2}h</small></a>'
        for i, (num, label, person) in enumerate(rows))
    rail = (f'<nav class="triage-list" aria-label="Filter {noun}" data-queue="{queue}">'
            f'<input type="search" class="field" aria-label="Filter {noun}" placeholder="Filter {noun}">'
            f'<div class="row">{tabs}</div><div class="triage-rows">{items}'
            '<p role="status" hidden>No matching results</p></div></nav>')
    if key.endswith("-list"):
        return rail
    back = link("Back to " + noun, queue + "-list", "triage-back", "back")
    if loading:
        body = f'<p role="status">Loading #{number}…</p>' + link("Show result", queue + "-next")
    else:
        actions = link("Open on GitHub", "work-host-error") if reviews else link("Start a thread", "chat-empty", "primary")
        actions += '<details><summary aria-label="More actions">•••</summary>' + link("Linked activity", "crew-activity") + '</details>'
        body = (f'<div class="triage-head"><h1>{name} <small>#{number}</small></h1>{actions}</div>'
                f'<p>Open · {author} · Atlas</p>')
        if reviews:
            body += '<div class="row">' + link("Conversation", queue, "" if key == "work-diff" else "active") + link("Files changed", "work-diff", "active" if key == "work-diff" else "") + '</div>'
        if key in ("work-diff", "work-issue-comment", "work-review-failed"):
            body += f'<h3>{title}</h3>'
        body += ('<div class="triage-info"><div>' + content + '</div><div>'
                 + f'<small>Assignee</small><p>{author}</p><small>Labels</small><p>Desktop</p></div></div>')
    return rail + f'<div class="workarea triage-detail"><div class="scroll">{back}{body}</div></div>'
