---
title: Lovely Fashion Lab
emoji: 👗
colorFrom: yellow
colorTo: pink
sdk: gradio
sdk_version: 5.0.0
python_version: 3.10
app_file: app.py
pinned: false
license: apache-2.0
---

# Lovely Fashion Lab

A mobile-friendly AI virtual try-on and catalog prototype for Lovely Thrift Shop.

## Deploy free on Hugging Face ZeroGPU

1. Create/sign in to a Hugging Face account.
2. Create a new Space.
3. Choose **Gradio** as the SDK.
4. Choose **ZeroGPU** hardware if the option is available to your account.
5. Upload `app.py`, `requirements.txt`, and this `README.md`.
6. Wait for the Space to build, then open its URL on your Android phone.

Free ZeroGPU eligibility and daily usage quotas are controlled by Hugging Face and may change. A free account currently has a limited daily GPU quota; it is not unlimited.

## How to use

- Upload a clear, full-body adult model/person photo.
- Upload one or more clothing photos.
- For a garment photographed alone or on a mannequin, start with `flat-lay`.
- Choose `tops`, `bottoms`, or `one-pieces`.
- Choose Single, Korean Duo, or Triple Edit.
- Add product codes and generate.

Use the same person/model image each time if you want a consistent catalog model.

## Model and licensing

This app uses FASHN VTON v1.5, whose model card states Apache-2.0. Check all third-party component licenses and current model terms before business use. The code does not guarantee perfect garment preservation; inspect every output before using it in a product listing.

## Privacy

Images are sent to the hosted Space for processing. Do not upload private or sensitive images. Review the hosting provider's current privacy and retention terms.
