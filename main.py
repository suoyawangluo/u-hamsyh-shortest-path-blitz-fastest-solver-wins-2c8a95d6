import os
from heapq import heappush, heappop


def main():
    name = os.listdir('/input')[0]
    data = open('/input/' + name, 'rb').read()
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    adj = [[] for _ in range(n)]
    maxw = 0
    it = iter(nums)
    next(it)
    next(it)
    next(it)
    left = m
    if left:
        for u, v, w in zip(it, it, it):
            if u != v:
                adj[u].append((v, w))
                if w > maxw:
                    maxw = w
            left -= 1
            if left == 0:
                break

    # group queries by source: source -> {target: [answer indices]}
    by_source = {}
    i = 3 + 3 * m
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        d = by_source.get(s)
        if d is None:
            by_source[s] = d = {}
        lst = d.get(t)
        if lst is None:
            d[t] = [qi]
        else:
            lst.append(qi)

    ans = ['-1'] * q
    INF = 1 << 62
    is_target = bytearray(n)
    push = heappush
    pop = heappop
    # Many sources on a big node set: reuse dist via timestamps instead of
    # allocating a fresh list per source. Tiny weights: bucket Dijkstra
    # beats the heap. Otherwise plain heap Dijkstra.
    stamp_mode = len(by_source) * n > 4 * (m + q)
    bucket_mode = not stamp_mode and maxw <= 64
    dist = [0] * n if stamp_mode else None
    stamp = [0] * n if stamp_mode else None
    mark = 0

    for s, targets in by_source.items():
        if s in targets:
            for qi in targets.pop(s):
                ans[qi] = '0'
            if not targets:
                continue
        for t in targets:
            is_target[t] = 1
        remaining = len(targets)

        if stamp_mode:
            mark += 1
            dist[s] = 0
            stamp[s] = mark
            heap = [(0, s)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if is_target[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if stamp[v] != mark or nd < dist[v]:
                        stamp[v] = mark
                        dist[v] = nd
                        push(heap, (nd, v))
            for t, idxs in targets.items():
                is_target[t] = 0
                if stamp[t] == mark:
                    txt = str(dist[t])
                    for qi in idxs:
                        ans[qi] = txt
        elif bucket_mode:
            dist = [INF] * n
            dist[s] = 0
            buckets = {0: [s]}
            bheap = [0]
            finished = False
            while bheap and not finished:
                d = pop(bheap)
                nodes = buckets.pop(d, None)
                if nodes is None:
                    continue
                for u in nodes:
                    if d != dist[u]:
                        continue
                    if is_target[u]:
                        remaining -= 1
                        if remaining == 0:
                            finished = True
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            b = buckets.get(nd)
                            if b is None:
                                buckets[nd] = [v]
                                push(bheap, nd)
                            else:
                                b.append(v)
            for t, idxs in targets.items():
                is_target[t] = 0
                dt = dist[t]
                if dt != INF:
                    txt = str(dt)
                    for qi in idxs:
                        ans[qi] = txt
        else:
            dist = [INF] * n
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if is_target[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))
            for t, idxs in targets.items():
                is_target[t] = 0
                dt = dist[t]
                if dt != INF:
                    txt = str(dt)
                    for qi in idxs:
                        ans[qi] = txt

    out_name = (name[:-3] if name.endswith('.in') else name) + '.out'
    with open('/output/' + out_name, 'w') as f:
        f.write('\n'.join(ans))
        f.write('\n')


main()
