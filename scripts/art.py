"""Cards built on the codex artwork in scripts/art. They are always black, like the portrait."""
import base64, os
import kit

def picture(name, x, y, w, h):
    with open(os.path.join(kit.HERE, "art", name), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f'<image href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}"/>'

STACK = [("python", "Python"), ("cpp", "C++"), ("rust", "Rust"), ("js", "JavaScript"), ("html", "HTML"),
         ("react", "React"), ("mongodb", "MongoDB"), ("docker", "Docker"), ("git", "Git"), ("actions", "GitHub Actions")]

def tile(key, label):
    body = ('<rect width="160" height="166" rx="18" fill="#000"/>'
            + picture(key + ".jpg", 5, 8, 150, 121) + kit.word(label, 80, 150, 12.5, anchor="middle"))
    kit.save(f"stack-{key}.svg", kit.svg(160, 166, label, f"{label}, something I code with", body), themed=False)

def footer():
    body = ('<clipPath id="c"><rect width="846" height="432" rx="26"/></clipPath><g clip-path="url(#c)">'
            '<rect width="846" height="432" fill="#000"/>' + picture("footer.jpg", 0, 0, 846, 432) + "</g>"
            + kit.word("Thanks for reading", 48, 82, 28))
    kit.save("footer.svg", kit.svg(846, 432, "Thanks for reading",
        "A white meadow on black, petals and a butterfly rising into the empty sky.", body), themed=False)

if __name__ == "__main__":
    for key, label in STACK:
        tile(key, label)
    footer()
