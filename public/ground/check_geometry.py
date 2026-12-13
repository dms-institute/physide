from geometry import make
import itertools


def interference(d):
    boxes = [item[2].BoundingBox() for item in d.items]
    for i, j in itertools.combinations(range(len(boxes)), 2):
        a, b = boxes[i], boxes[j]
        if (
            min(
                min(getattr(a, c + "max"), getattr(b, c + "max"))
                - max(getattr(a, c + "min"), getattr(b, c + "min"))
                for c in "xyz"
            )
            < 0.0001
        ):
            continue
        one, two = d.items[i], d.items[j]
        result = one[2].intersect(two[2])
        vol = sum(s.Volume() for s in result.Solids())
        if vol > 0.001:
            yield (one[:2], two[:2], round(vol, 3))


if __name__ == "__main__":
    for key in ("actuator-bench", "shared-arm", "dog-with-arm", "centaur", "humanoid"):
        d = make(key)
        print(key, len(d.items), list(interference(d))[:14], flush=True)
