"""
可拖拽文本组件 - UI组件
"""
from PySide6 import QtCore, QtGui, QtWidgets


class DraggableTextItem(QtWidgets.QGraphicsTextItem):
    """可拖拽的文本图形项，拖动后发出位置变化信号"""
    
    # 信号：发出归一化位置 (0..1 相对于pixmap边界矩形)
    moved = QtCore.Signal(float, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFlags(
            QtWidgets.QGraphicsItem.ItemIsMovable | 
            QtWidgets.QGraphicsItem.ItemIsSelectable
        )
        self.setAcceptHoverEvents(True)
        self.setDefaultTextColor(QtGui.QColor("#FFFFFF"))
        self.setTextInteractionFlags(QtCore.Qt.NoTextInteraction)
        self._pixmap_rect = QtCore.QRectF(0, 0, 1, 1)

    def set_pixmap_rect(self, rect: QtCore.QRectF):
        """设置图片的边界矩形，用于计算相对位置"""
        self._pixmap_rect = rect

    def mouseReleaseEvent(self, event):
        """鼠标释放时计算并发出相对位置"""
        super().mouseReleaseEvent(event)
        
        # 计算文本项中心相对于pixmap矩形的归一化位置
        center = self.mapToScene(self.boundingRect().center())
        
        if not self._pixmap_rect.isNull():
            rel_x = (center.x() - self._pixmap_rect.left()) / max(1.0, self._pixmap_rect.width())
            rel_y = (center.y() - self._pixmap_rect.top()) / max(1.0, self._pixmap_rect.height())
            rel_x = min(max(rel_x, 0.0), 1.0)
            rel_y = min(max(rel_y, 0.0), 1.0)
            self.moved.emit(rel_x, rel_y)