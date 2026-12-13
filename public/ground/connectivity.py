from geometry import make
from itertools import combinations


def contacts(d):
    groups = list(range(len(d.items)))
    boxes = [i[2].BoundingBox() for i in d.items]
    for i, j in combinations(range(len(groups)), 2):
        if groups[i] == groups[j]:
            continue
        a, b = boxes[i], boxes[j]
        if (
            min(
                min(getattr(a, c + "max"), getattr(b, c + "max"))
                - max(getattr(a, c + "min"), getattr(b, c + "min"))
                for c in "xyz"
            )
            < -0.001
        ):
            continue
        if d.items[i][2].distance(d.items[j][2]) < 0.001:
            old, new = groups[i], groups[j]
            groups = [new if g == old else g for g in groups]
    return [[item[:2] for i, item in enumerate(d.items) if groups[i] == key] for key in set(groups)]


if __name__ == "__main__":
    for k in ["actuator-bench", "shared-arm", "wheeled-dog", "dog-with-arm", "centaur", "humanoid"]:
        print(k, [(len(g), g[:1]) for g in contacts(make(k))], flush=True)
