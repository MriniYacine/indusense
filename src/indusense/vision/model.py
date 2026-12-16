"""Convolutional auto-encoder: 3 strided convolutions down to a latent map, 3 transposed convolutions back up."""

import math

import keras
import tensorflow as tf
from keras import layers

from indusense import config
from indusense.vision.dataset import IMAGE_SIZE

LATENT = "latent"


def ssim_loss(y_true, y_pred):
    return 1.0 - tf.reduce_mean(tf.image.ssim(y_true, y_pred, max_val=1.0))


LOSSES = {"mse": "mse", "ssim": ssim_loss}


def autoencoder(filters: tuple[int, int, int] = (32, 64, 128), latent_channels: int = 128, loss: str = "mse",
                learning_rate: float = 1e-3, input_shape: tuple[int, int, int] = (IMAGE_SIZE, IMAGE_SIZE, 3),
                name: str = "autoencodeur", dense_latent: int | None = None,
                seed: int = config.RANDOM_SEED) -> keras.Model:
    """Each convolution halves the image side; the third one outputs `latent_channels` maps. With `dense_latent`,
    those maps are flattened and squeezed into a single vector of that size (a global bottleneck) before decoding.
    The seed fixes the initial weights and the order in which training images are shuffled."""
    keras.utils.set_random_seed(seed)
    inputs = keras.Input(input_shape)
    x = layers.Conv2D(filters[0], 3, strides=2, padding="same", activation="relu")(inputs)
    x = layers.Conv2D(filters[1], 3, strides=2, padding="same", activation="relu")(x)
    if dense_latent:
        x = layers.Conv2D(latent_channels, 3, strides=2, padding="same", activation="relu")(x)
        grid = tuple(x.shape[1:])
        x = layers.Dense(dense_latent, activation="relu", name=LATENT)(layers.Flatten()(x))
        x = layers.Reshape(grid)(layers.Dense(math.prod(grid), activation="relu")(x))
    else:
        x = layers.Conv2D(latent_channels, 3, strides=2, padding="same", activation="relu", name=LATENT)(x)
    x = layers.Conv2DTranspose(filters[1], 3, strides=2, padding="same", activation="relu")(x)
    x = layers.Conv2DTranspose(filters[0], 3, strides=2, padding="same", activation="relu")(x)
    outputs = layers.Conv2DTranspose(input_shape[-1], 3, strides=2, padding="same", activation="sigmoid")(x)
    model = keras.Model(inputs, outputs, name=name)
    model.compile(optimizer=keras.optimizers.Adam(learning_rate), loss=LOSSES[loss])
    return model


def compression_ratio(model: keras.Model) -> float:
    """Values in the input image divided by values in the latent map."""
    return math.prod(model.input_shape[1:]) / math.prod(model.get_layer(LATENT).output.shape[1:])
