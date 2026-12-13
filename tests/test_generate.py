from t2s.generate import examples_by_split, generate_examples


def test_heldout_split_has_no_template_overlap_and_enough_questions() -> None:
    examples = generate_examples()
    split_examples = examples_by_split(examples)
    train_templates = {example.template for example in split_examples["train"]}
    val_templates = {example.template for example in split_examples["val"]}
    test_templates = {example.template for example in split_examples["test"]}

    assert len(split_examples["test"]) >= 100
    assert test_templates.isdisjoint(train_templates)
    assert test_templates.isdisjoint(val_templates)
    assert split_examples["train"]
    assert split_examples["val"]
