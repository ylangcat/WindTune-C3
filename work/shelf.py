# -*- coding: utf-8 -*-
"""Shelf packing of square covers on the bottom side: rows of equal-height covers, each row packed left-to-right."""
import gallery_search as G

def row_slots(s, y, gap, margin=2.0, xstep=0.25):
    slots = []
    x = margin
    while x + s <= 100 - margin + 1e-6:
        if G.free(x, y, x+s-0.02, y+s-0.02):
            slots.append(round(x, 2)); x += s + gap
        else:
            x += xstep
    return slots

def best_shelves(s, gap, min_covers=12):
    ys = [round(2.0 + i*0.5, 2) for i in range(int((70-2.0-s)/0.5)+1)]
    rows = []
    for y in ys:
        sl = row_slots(s, y, gap)
        if sl: rows.append((y, sl))
    # DP: pick rows spaced >= s+gap; maximize total covers; backpointers
    step = 0.5
    sep = int(round((s + gap)/step))
    n = len(rows)
    best = [0]*n; prev = [-1]*n; take = [None]*n
    for i in range(n):
        # option skip: inherit from i-1
        cand_skip = (best[i-1], prev[i-1], take[i-1]) if i > 0 else (0, -1, None)
        # option take row i with all its slots
        pi = i - sep
        if pi >= 0:
            base = best[pi]; bp = prev[pi]
        else:
            base = 0; bp = -1
        cnt = len(rows[i][1])
        if base + cnt > cand_skip[0]:
            best[i] = base + cnt; prev[i] = bp if pi >= 0 else -1; take[i] = True
        else:
            best[i] = cand_skip[0]; prev[i] = cand_skip[1]; take[i] = cand_skip[2]
    # reconstruct chain of taken rows (take flag marks whether row i was taken in the best solution ending at i)
    chain = []
    i = n - 1
    # rebuild: walk i; if take[i] true -> row i taken, jump to i-sep; else i-1
    while i >= 0:
        if take[i]:
            chain.append(rows[i]); i -= sep
        else:
            i -= 1
    chain.reverse()
    return best[-1] if n else 0, chain

if __name__ == '__main__':
    for s in (20, 18, 17, 16, 15, 14, 13, 12, 11, 10):
        gap = round(s*0.12, 2)
        tot, ch = best_shelves(s, gap)
        print('s=%.0f gap=%.2f max covers=%d rows=%s' % (s, gap, tot, [(r[0], len(r[1]), r[1]) for r in ch]))
