def torch_default_data_collator(features: List[Dict[str, Any]]) -> Dict[str, torch.Tensor]:
    """
    Default data collator that is used to batch together samples.
    Args:
        features: list of features to batch together
    Returns:
        Dictionary of batched inputs
    """
    # Default behavior: pad tensors to the maximum length in the batch
    batch = {}
    for k in features[0].keys():
        if isinstance(features[0][k], torch.Tensor):
            batch[k] = torch.stack([f[k] for f in features])
        elif isinstance(features[0][k], (int, float)):
            batch[k] = torch.tensor([f[k] for f in features], dtype=torch.float32)
        elif isinstance(features[0][k], str):
            batch[k] = [f[k] for f in features]
        else:
            raise ValueError(f"Unsupported data type for feature '{k}'")
    return batch
