// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <KLocalizedString>
#include <QComboBox>
#include <QKeyEvent>
#include <QListWidget>
#include <QScreen>
#include <QStyle>

// The combo's model remains the shader ABI. Only the popup has navigation rows.
class MaterialPicker final : public QComboBox
{
    struct Group { QString title; QStringList keys; };
    const QList<Group> groups{
        {i18n("Glass & opals"), {"acrylic", "liquid", "milky-opal", "black-opal"}},
        {i18n("Animated"), {"slime", "riptide", "retro"}},
        {i18n("Gems"), {"diamond", "emerald", "ruby", "sapphire", "topaz", "garnet", "alexandrite"}},
        {i18n("Colored stones"), {"jade", "amber", "labradorite", "fluorite", "aquamarine", "tourmaline", "malachite"}},
        {i18n("Quartz & agate"), {"amethyst", "citrine", "quartz", "rose-quartz", "smoky-quartz", "agate", "onyx"}},
        {i18n("Natural glass"), {"obsidian", "snowflake-obsidian", "rainbow-obsidian", "moldavite", "tektite", "libyan-desert-glass"}},
        {i18n("Rocks"), {"pumice", "granite", "marble", "basalt", "slate", "sandstone", "travertine"}},
        {i18n("Ornamental & metallic"), {"patina", "lapis-lazuli", "tiger-eye", "jasper", "geode", "pyrite", "bismuth"}},
    };
    QListWidget *list = new QListWidget(this);
    int group = -1, first = 0, capacity = 8, line = 0;
    int total() const { return group < 0 ? groups.size() : groups[group].keys.size() + 1; }
    int span() const { return total() > capacity ? capacity - 2 : capacity; }
    int active() const
    {
        const auto key = currentData().toString();
        if (group >= 0) return qMax(1, int(groups[group].keys.indexOf(key)) + 1);
        for (int i = 0; i < groups.size(); ++i)
            if (groups[i].keys.contains(key)) return i;
        return 0;
    }
    void render(int focus)
    {
        list->clear();
        first = focus / span() * span();
        auto add = [&](const QString &text, int index, bool marked = false) {
            auto *item = new QListWidgetItem((marked ? QStringLiteral("✓  ") : QStringLiteral("     ")) + text, list);
            item->setData(Qt::UserRole, index);
            item->setSizeHint(QSize(0, line));
            if (index == focus) list->setCurrentItem(item);
        };
        if (first) add(i18n("‹ Previous page"), -2);
        for (int i = first; i < qMin(first + span(), total()); ++i) {
            if (group < 0) add(groups[i].title + QStringLiteral("   ›"), i, i == active());
            else if (!i) add(i18n("‹ Back"), i);
            else {
                const int row = findData(groups[group].keys[i - 1]);
                add(itemText(row), i, row == currentIndex());
            }
        }
        if (first + span() < total()) add(i18n("Next page ›"), -3);
    }
    void back()
    {
        if (group < 0) return;
        const int previous = group;
        group = -1;
        render(previous);
    }
    void choose(int i)
    {
        if (i == -2) render(first - 1);
        else if (i == -3) render(first + span());
        else if (group < 0) { group = i; render(active()); }
        else if (!i) back();
        else {
            const int row = findData(groups[group].keys[i - 1]);
            hidePopup();
            if (row >= 0 && row != currentIndex()) { setCurrentIndex(row); Q_EMIT activated(row); }
        }
    }
public:
    explicit MaterialPicker(QWidget *parent) : QComboBox(parent)
    {
        list->setWindowFlags(Qt::Popup | Qt::FramelessWindowHint);
        list->setObjectName(QStringLiteral("materialPages"));
        list->setAccessibleName(i18n("Material categories and choices"));
        list->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
        list->setVerticalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
        list->installEventFilter(this);
        list->viewport()->installEventFilter(this);
        connect(list, &QListWidget::itemClicked, this, [this](QListWidgetItem *item) { choose(item->data(Qt::UserRole).toInt()); });
    }
    void showPopup() override
    {
        const QRect area = screen()->availableGeometry();
        const QPoint pos = mapToGlobal(QPoint());
        const int above = pos.y() - area.top(), below = area.bottom() + 1 - pos.y() - height();
        line = fontMetrics().height() + 12;
        const int frame = list->frameWidth() * 2;
        capacity = qBound(3, (qMax(above, below) - frame) / line, 8);
        int w = width();
        for (const auto &g : groups) w = qMax(w, fontMetrics().horizontalAdvance(g.title) + 80);
        for (int i = 0; i < count(); ++i) w = qMax(w, fontMetrics().horizontalAdvance(itemText(i)) + 60);
        w = qMin(w, area.width());
        const int h = capacity * line + frame;
        const int y = below >= h || below >= above ? pos.y() + height() : pos.y() - h;
        group = -1;
        render(active());
        list->setGeometry(qBound(area.left(), pos.x(), area.right() + 1 - w), qMax(area.top(), y), w, h);
        list->show();
        list->setFocus(Qt::PopupFocusReason);
    }
    void hidePopup() override { list->hide(); QComboBox::hidePopup(); }
protected:
    void wheelEvent(QWheelEvent *event) override { event->ignore(); }
    void keyPressEvent(QKeyEvent *event) override
    {
        switch (event->key()) {
        case Qt::Key_Enter: case Qt::Key_Return: case Qt::Key_Space: case Qt::Key_F4:
        case Qt::Key_Up: case Qt::Key_Down: case Qt::Key_Right: showPopup(); break;
        default: event->ignore();
        }
    }
    bool eventFilter(QObject *obj, QEvent *event) override
    {
        if ((obj == list || obj == list->viewport()) && event->type() == QEvent::MouseButtonPress) {
            const auto position = static_cast<QMouseEvent *>(event)->globalPosition().toPoint();
            if (!list->rect().contains(list->mapFromGlobal(position))) {
                list->setAttribute(Qt::WA_NoMouseReplay);
                hidePopup();
                return true;
            }
        }
        if (obj == list->viewport() && event->type() == QEvent::Wheel) return true;
        if (obj == list && event->type() == QEvent::KeyPress && list->currentItem()) {
            const int i = list->currentItem()->data(Qt::UserRole).toInt();
            switch (static_cast<QKeyEvent *>(event)->key()) {
            case Qt::Key_Left: back(); break;
            case Qt::Key_Escape: hidePopup(); break;
            case Qt::Key_Right: if (group < 0) choose(i); break;
            case Qt::Key_Enter: case Qt::Key_Return: case Qt::Key_Space: choose(i); break;
            case Qt::Key_Down: render((i + 1) % total()); break;
            case Qt::Key_Up: render((i + total() - 1) % total()); break;
            default: return QComboBox::eventFilter(obj, event);
            }
            return true;
        }
        return QComboBox::eventFilter(obj, event);
    }
};
