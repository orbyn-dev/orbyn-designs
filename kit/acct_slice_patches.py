"""CSS and small fixes found by the by-eye pass over the acct-*, sync-*, devices-* and signout-* frames. apply(s) -> s. Filled in as the pass finds defects."""


def add_css(s, css):
    assert '</style>' in s
    return s.replace('</style>', css + '</style>', 1)


def apply(s):
    # Windows build: no traffic lights, toggle and arrows from the left edge, window controls at the right end of the 44 px bar.
    s = add_css(s, '.app.uni.win>.tb{padding-left:12px}.app.uni.win>.tb .lights{display:none}'
                   '.app.uni>.winc{position:absolute;right:0;top:0;height:44px;display:flex;z-index:7}'
                   '.winc .wcb{width:46px;height:44px;display:inline-grid;place-items:center;color:var(--t2)}')
    # The signed-out Account card was narrower than the notes beside it; sign-in links wrap without a dangling dot; the conflict table header shares the rows' columns;
    # in a narrow window the sync icon at the right end of the title bar leaves room for the thread's own header actions.
    s = add_css(s, '.ac-card.ac-full{max-width:none}.ac-lnks{gap:6px 18px}'
                   '.ac-merge{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr) minmax(0,1fr) 148px}'
                   '.app.uni:has(>.ac-tbc) .ph .acts{margin-right:44px}.app.uni:has(>.ac-tbc) .ph.bar .sub{display:none}')
    return s
