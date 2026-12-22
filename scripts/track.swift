import Foundation
import AVFoundation
import Vision

let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1])
let outPath = args[2]
let asset = AVURLAsset(url: url)
let dur = CMTimeGetSeconds(asset.duration)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = CMTime(seconds: 0.05, preferredTimescale: 600)
gen.requestedTimeToleranceAfter = CMTime(seconds: 0.05, preferredTimescale: 600)
gen.maximumSize = CGSize(width: 1080, height: 1920)
var results: [[String: Any]] = []
var t = 0.2
while t < dur - 0.1 {
    let cm = CMTime(seconds: t, preferredTimescale: 600)
    if let cg = try? gen.copyCGImage(at: cm, actualTime: nil) {
        let req = VNDetectFaceRectanglesRequest()
        let handler = VNImageRequestHandler(cgImage: cg, options: [:])
        try? handler.perform([req])
        if let f = req.results?.first {
            let b = f.boundingBox
            results.append(["t": t, "x": Double(b.midX), "y": 1.0 - Double(b.midY), "w": Double(b.width), "h": Double(b.height)])
        } else {
            results.append(["t": t, "x": -1.0, "y": -1.0, "w": 0.0, "h": 0.0])
        }
    }
    t += 0.5
}
let data = try! JSONSerialization.data(withJSONObject: results, options: [])
try! data.write(to: URL(fileURLWithPath: outPath))
print("samples", results.count, "missing", results.filter{ ($0["x"] as! Double) < 0 }.count)
