from src.core.tags import services


def run():
    tags_iniciales = ["tag1", "tag2", "tag3"]

    for tag in tags_iniciales:
        pude, text, tag = services.create_tag(tag)
        print(text)
        print(tag)
