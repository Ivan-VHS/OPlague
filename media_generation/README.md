# OPlague: media-generation quality lane

Create accurate documentation imagery, animated walk-throughs and narrated explainers for device and driver workflows.

## Use

```bash
python media_generation/prompt_builder.py --modality image --brief "Illustrate a generic driver package inspection flow"
python media_generation/prompt_builder.py --modality gif --brief "Show a conceptual review sequence" --motion "Keep each step label stable"
python media_generation/prompt_builder.py --modality video --brief "Explain the safe review workflow"
python media_generation/prompt_builder.py --modality audio --brief "Describe calm narration and interface sounds"
python media_generation/quality_gate.py
python -m unittest discover -s tests -p 'test_media_generation*.py' -v
```

## Safety boundary

Synthetic media is for education and documentation only. It must not be represented as a live PnP inventory, real driver package, signature validation, hardware compatibility result or security evidence. Use captured test data for factual demonstrations and label simulated screens.

The quality gate checks provenance, path safety, file hashes and available dimensions/audio/video metadata. Human review is mandatory before publication.
