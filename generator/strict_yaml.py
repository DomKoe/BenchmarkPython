"""YAML that refuses a repeated key, where PyYAML would keep the last one."""
import yaml


class _Loader(yaml.SafeLoader):
    def compose_mapping_node(self, anchor):
        node = super().compose_mapping_node(anchor)
        seen = set()
        for key, _ in node.value:
            if isinstance(key, yaml.ScalarNode):
                if (key.tag, key.value) in seen:
                    raise yaml.MarkedYAMLError(problem=f'repeated key {key.value!r}',
                                               problem_mark=key.start_mark)
                seen.add((key.tag, key.value))
        return node


def load(text, where):
    """Parse text; an error names the file it came from."""
    try:
        return yaml.load(text, Loader=_Loader)
    except yaml.YAMLError as error:
        raise ValueError(f'{where}: {error}') from None
