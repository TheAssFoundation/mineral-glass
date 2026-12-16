# SPDX-License-Identifier: GPL-3.0-or-later
"""Sample the installed widget renderer, including its profile loader and shader pack."""
import os
from pathlib import Path


def texture():
    os.environ.update(QSG_RHI_BACKEND='vulkan', QT_QUICK_BACKEND='rhi',
                      QSG_RENDER_LOOP='basic', QT_FORCE_STDERR_LOGGING='1')
    from PyQt6.QtCore import QUrl
    from PyQt6.QtGui import QGuiApplication, QImage
    from PyQt6.QtQuick import QQuickView, QSGRendererInterface

    app = QGuiApplication(['mineral-kite'])
    view = QQuickView(QUrl.fromLocalFile(str(Path(__file__).with_name('Texture.qml'))))
    if view.status() != QQuickView.Status.Ready:
        raise RuntimeError('\n'.join(e.toString() for e in view.errors()))
    # The first frame primes the widget's backdrop and blur chain. grabWindow
    # on an unexposed QQuickView renders only our own scene into a texture.
    view.grabWindow()
    image = view.grabWindow().convertToFormat(QImage.Format.Format_RGBA8888)
    if image.isNull() or view.rendererInterface().graphicsApi() != QSGRendererInterface.GraphicsApi.VulkanRhi:
        raise RuntimeError('Mineral Glass needs the Qt Quick Vulkan renderer')
    data = image.constBits().asstring(image.sizeInBytes())
    if min(data[3::4]) < 250:
        raise RuntimeError('Incomplete material texture; keeping previous cursors')
    print(f'Mineral Glass model {view.rootObject().property("model")}, {image.width()}×{image.height()} Vulkan')
    return image.width(), image.height(), data
