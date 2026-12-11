import Foundation
import Vision
import ImageIO

let args = CommandLine.arguments
guard args.count > 1 else {
    fputs("Usage: mac_ocr <image_path>\n", stderr)
    exit(1)
}

let url = URL(fileURLWithPath: args[1])
guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
      let cgImage = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
    fputs("Failed to load image\n", stderr)
    exit(1)
}

let request = VNRecognizeTextRequest { request, error in
    if let error = error {
        fputs("Vision OCR error: \(error)\n", stderr)
        return
    }
    guard let observations = request.results as? [VNRecognizedTextObservation] else { return }
    // Sort top-to-bottom (Vision boundingBox origin is bottom-left)
    let sorted = observations.sorted { a, b in
        if abs(a.boundingBox.origin.y - b.boundingBox.origin.y) > 0.02 {
            return a.boundingBox.origin.y > b.boundingBox.origin.y
        }
        return a.boundingBox.origin.x < b.boundingBox.origin.x
    }
    for obs in sorted {
        if let topCandidate = obs.topCandidates(1).first {
            print(topCandidate.string)
        }
    }
}
request.recognitionLevel = .accurate
request.usesLanguageCorrection = true

let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
do {
    try handler.perform([request])
} catch {
    fputs("Perform error: \(error)\n", stderr)
    exit(1)
}
