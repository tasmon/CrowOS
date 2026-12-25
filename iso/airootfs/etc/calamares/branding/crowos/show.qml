import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Timer {
        id: advanceTimer
        interval: 4000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Image {
            id: background
            source: "wallpaper.png"
            anchors.fill: parent
            fillMode: Image.PreserveAspectCrop
        }
        Image {
            id: logo
            source: "logo.png"
            width: 150
            height: 150
            anchors.centerIn: parent
            fillMode: Image.PreserveAspectFit
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: logo.bottom
            anchors.topMargin: 20
            color: "#ffffff"
            font.pixelSize: 22
            text: "Installing CrowOS..."
        }
    }

    Slide {
        Image {
            source: "wallpaper.png"
            anchors.fill: parent
            fillMode: Image.PreserveAspectCrop
        }
        Text {
            anchors.centerIn: parent
            width: parent.width * 0.8
            horizontalAlignment: Text.Center
            wrapMode: Text.WordWrap
            color: "#ffffff"
            font.pixelSize: 20
            text: "CrowOS is based on Arch Linux with GNOME 51.\nApps come from Flathub. The install can take a few minutes."
        }
    }

    function onActivate() {
        presentation.currentSlide = 0;
    }
}
