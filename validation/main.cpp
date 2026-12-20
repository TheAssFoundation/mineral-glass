// SPDX-License-Identifier: GPL-3.0-or-later
#include <QApplication>
#include <QComboBox>
#include <QDoubleSpinBox>
#include <QListWidget>
#include <QPainter>
#include <QScreen>
#include <QTabWidget>
#include <QTest>
#include <KPluginFactory>
#include <KCModule>
#include <KWindowEffects>
#include <KConfig>
#include "../effect/wallpaperoptics.h"
using namespace GlassMaterials;
#define REQUIRE(x) do { if (!(x)) qFatal("Failed %s at %d", #x, __LINE__); } while (false)
class Pane : public QWidget {
public:
    bool grid;
    Pane(bool g) : QWidget(nullptr, Qt::FramelessWindowHint), grid(g) { setAttribute(Qt::WA_TranslucentBackground,!g); }
    void paintEvent(QPaintEvent *) override {
        QPainter p(this);
        if(grid){
            QLinearGradient grad(0,0,width(),height());grad.setColorAt(0,QColor("#153567"));grad.setColorAt(.55,QColor("#b75538"));grad.setColorAt(1,QColor("#17494c"));p.fillRect(rect(),grad);
            p.setPen(QPen(QColor(255,255,255,145),2));
            for(int x=0;x<width();x+=24)p.drawLine(x,0,x,height());
            for(int y=0;y<height();y+=24)p.drawLine(0,y,width(),y);
        }else{
            p.fillRect(rect(),QColor(8,20,36,85));p.setPen(Qt::white);p.setFont(QFont("Sans",width()<380 ? 12 : 22));p.drawText(rect(),Qt::AlignCenter,QString("LiquidGL   /   %1 × %2").arg(width()).arg(height()));
        }
    }
};
int main(int argc,char **argv){
    QApplication app(argc,argv);
    const QString mode=argv[1];
    if(mode=="grid"){
        Pane bg(true),glass(false);bg.showFullScreen();QTest::qWait(400);glass.resize(qEnvironmentVariable("PANE_W", "640").toInt(),qEnvironmentVariable("PANE_H", "640").toInt());glass.show();KWindowEffects::enableBlurBehind(glass.windowHandle(),true);return app.exec();
    }
    if(mode=="pack"){
        KConfig config(QStringLiteral("probe"),KConfig::SimpleConfig); KConfigGroup group(&config,"Effect-liquidglass");
        for(int i=0;i<=200;i++){
            QJsonObject doc{{"version",1},{shaderKey,"liquid"},{"values",QJsonObject{{"MagnifyGlassStrength",i*.001}}},{"shaderProfiles",QJsonObject{{"liquid",QJsonObject{{"refractionGain",1},{"bezelGain",4}}}}}};
            group.writeEntry("UnifiedMaterial",QJsonDocument(doc).toJson(QJsonDocument::Compact));
            auto profile=readUnified(group,{});auto s=shaderSettings(profile);auto w=wallpaperOptics(profile,false);
            REQUIRE(s.model==Liquid && w["parameters"].value<QVector4D>()==s.optics);
            printf("%d %.9g %.9g %.9g\n",i,w["refraction"].toDouble(),s.optics.x(),s.optics.y());
        }
        return 0;
    }
    auto res=KPluginFactory::instantiatePlugin<KCModule>(KPluginMetaData(argv[2]));REQUIRE(res);
    auto *k=res.plugin;k->load();auto *w=k->widget();auto *combo=w->findChild<QComboBox*>("globalShader");REQUIRE(combo && combo->count()==48);
    auto *tabs=w->findChild<QTabWidget*>("settingsTabs");w->resize(1060,740);w->show();
    for(int i=0;i<tabs->count()&&!combo->isVisible();++i)tabs->setCurrentIndex(i);
    QTest::qWait(350);REQUIRE(combo->isVisible());
    auto *list=combo->findChild<QListWidget*>("materialPages");
    if(mode=="old"){combo->showPopup();QTest::qWait(1350);return 0;}
    REQUIRE(list);auto *spin=w->findChild<QDoubleSpinBox*>("kcfg_MagnifyGlassStrength");REQUIRE(spin);
    auto key=[&](Qt::Key code){QTest::keyClick(list,code);};
    auto click=[&](int row){auto pt=list->visualItemRect(list->item(row)).center();REQUIRE(list->viewport()->rect().contains(pt));QTest::mouseClick(list->viewport(),Qt::LeftButton,{},pt);};
    if(mode=="manual"){return app.exec();}
    if(mode=="edges"){
        const auto area=combo->screen()->availableGeometry();
        const auto original=combo->currentIndex();const bool dirty=k->needsSave();
        for(bool low:{false,true}){
            const auto target=low ? area.bottomRight()-QPoint(combo->width(),combo->height()) : area.topLeft();
            w->move(w->pos()+target-combo->mapToGlobal(QPoint()));QTest::qWait(50);
            combo->showPopup();QTest::qWait(50);
            qInfo()<<area<<list->geometry()<<combo->mapToGlobal(QPoint());
            REQUIRE(area.contains(list->geometry()));
            auto pt=list->visualItemRect(list->item(2)).center();
            QTest::mouseMove(list->viewport(),pt);
            QWheelEvent wheel(pt,list->viewport()->mapToGlobal(pt),{},QPoint(0,-120),Qt::NoButton,Qt::NoModifier,Qt::NoScrollPhase,false);
            QApplication::sendEvent(list->viewport(),&wheel);
            key(Qt::Key_Escape);QApplication::sendEvent(combo,&wheel);
            REQUIRE(combo->currentIndex()==original && k->needsSave()==dirty);
        }
        puts("PASS edge placement, hover and wheel");return 0;
    }
    if(mode=="pages"){
        auto f=combo->font();f.setPixelSize(88);combo->setFont(f);QTest::qWait(50);
        combo->showPopup();QTest::qWait(50);QSet<int> focused;
        REQUIRE(list->count()<8);
        for(int i=0;i<8;i++){focused.insert(list->currentItem()->data(Qt::UserRole).toInt());key(Qt::Key_Down);}
        REQUIRE(focused.size()==8);key(Qt::Key_Escape);
        puts("PASS keyboard paging");return 0;
    }
    if(mode=="film"){
        QTest::qWait(900);combo->showPopup();QTest::qWait(1100);click(2);QTest::qWait(1100);key(Qt::Key_Left);QTest::qWait(750);click(0);QTest::qWait(950);click(2);QTest::qWait(1000);combo->showPopup();QTest::qWait(640);key(Qt::Key_Escape);QTest::qWait(750);return 0;
    }
    int changes=0;QObject::connect(combo,&QComboBox::currentIndexChanged,[&]{++changes;});
    const auto original=combo->currentIndex();const bool dirty=k->needsSave();combo->showPopup();QTest::qWait(80);REQUIRE(list->count()==8);
    key(Qt::Key_Down);key(Qt::Key_Right);key(Qt::Key_Left);key(Qt::Key_Escape);
    REQUIRE(combo->currentIndex()==original && !changes && dirty==k->needsSave() && !list->isVisible());
    spin->setValue(.023);QSet<int> seen;
    for(int group=0;group<8;group++){
        combo->showPopup();click(group);const int n=list->count();REQUIRE(n<=8);key(Qt::Key_Left);REQUIRE(list->currentRow()==group);combo->hidePopup();
        for(int i=1;i<n;i++){
            combo->showPopup();click(group);int old=combo->currentIndex();changes=0;auto label=list->item(i)->text();click(i);
            REQUIRE(!list->isVisible() && changes==(old!=combo->currentIndex()));REQUIRE(label.endsWith(combo->currentText()));
            REQUIRE(shaderKeys.at(combo->currentIndex())==combo->currentData().toString());seen.insert(combo->currentIndex());
            combo->showPopup();key(Qt::Key_Return);key(Qt::Key_Return);REQUIRE(changes==(old!=combo->currentIndex()));
        }
    }
    REQUIRE(seen.size()==48);combo->showPopup();click(0);click(2);spin->setValue(.023);k->save();k->load();
    REQUIRE(combo->currentData()=="liquid" && spin->value()==.023);puts("PASS 48 leaves, canonical indexes, keyboard, cancellation, repeat and Apply/reload");
    combo->setCurrentIndex(BlackOpal);spin->setValue(.037);combo->setCurrentIndex(Liquid);REQUIRE(spin->value()==.023);
    auto *preset=w->findChild<QComboBox*>("kcfg_MaterialPreset");REQUIRE(preset && preset->count()==4);
    for(int i=0;i<4;i++){
        preset->setCurrentIndex(i);Q_EMIT preset->activated(i);k->save();k->load();
        KConfig config("kwinrc",KConfig::SimpleConfig);auto profile=readUnified(KConfigGroup(&config,"Effect-liquidglass"),{});
        auto geometry=profile["geometry"].toObject();auto calibration=profile["multipliers"].toObject();
        REQUIRE(shaderSettings(profile).model==Liquid);
        for(const auto &c:components){
            auto width=[&](const char *name){return bandWidth(640,geometry[name].toDouble(),calibration[c].toDouble(1));};
            printf("%s %s bevel %.2f bezel %.2f region %.2f\n",qPrintable(preset->itemText(i)),qPrintable(c),width("BevelRatio"),width("BezelRatio"),width("RefractionRatio"));
        }
    }
    REQUIRE(bandWidth(640,.4f,4)==256);
    KConfig legacy("legacy",KConfig::SimpleConfig);KConfigGroup g(&legacy,"Effect-liquidglass");
    g.writeEntry("GlobalMaterialProfile", QByteArray(R"({"OpticalShader":"liquid","shaderProfiles":{"liquid":{"refraction":8,"bevelDepth":64}}})"));
    auto migrated=shaderSettings(readUnified(g,{}));REQUIRE(migrated.model==Liquid && migrated.optics.x()==1 && migrated.optics.y()==4);
    puts("PASS migration, cap, profiles, presets and component widths");
}
