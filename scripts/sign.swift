// 用官方 Ed25519 私钥给外观的内容指纹签名（只在维护者本机运行，CI 不签名）。
// 私钥存在 macOS 钥匙串，条目服务名 izumiii.suzu.theme-signing，不落盘、不输出。
// 签名对象与 App 的 ThemeVerification.verifySignature 一致：指纹十六进制字符串的 UTF-8 字节。
//
// 用法：swift scripts/sign.swift <contentDigest> [...]    每行输出一个 Base64 签名
//       swift scripts/sign.swift --check                  只核对私钥与 App 内置公钥是否配对
import CryptoKit
import Foundation

let officialPublicKey = "5IdJBExt2HtCR6Ua21qovgh4j5sNs4YjdrxnnbhMz30="

func loadKey() -> Curve25519.Signing.PrivateKey {
    let p = Process(), out = Pipe()
    p.executableURL = URL(fileURLWithPath: "/usr/bin/security")
    p.arguments = ["find-generic-password", "-s", "izumiii.suzu.theme-signing", "-w"]
    p.standardOutput = out
    p.standardError = FileHandle.nullDevice
    do { try p.run() } catch { fputs("无法调用 security\n", stderr); exit(2) }
    let data = out.fileHandleForReading.readDataToEndOfFile()
    p.waitUntilExit()
    guard p.terminationStatus == 0,
          let text = String(data: data, encoding: .utf8)?.trimmingCharacters(in: .whitespacesAndNewlines) else {
        fputs("钥匙串里没有 izumiii.suzu.theme-signing\n", stderr); exit(2)
    }
    // 64 位十六进制串恰好也是合法 Base64（会解出 48 字节），所以先按十六进制解
    var raw: Data? = nil
    if text.count == 64, text.allSatisfy(\.isHexDigit) {
        var bytes = [UInt8]()
        var i = text.startIndex
        while i < text.endIndex {
            let j = text.index(i, offsetBy: 2)
            guard let b = UInt8(text[i..<j], radix: 16) else { break }
            bytes.append(b); i = j
        }
        if bytes.count == 32 { raw = Data(bytes) }
    }
    if raw == nil { raw = Data(base64Encoded: text) }
    guard let r = raw else { fputs("私钥格式无法识别（需 Base64 或十六进制）\n", stderr); exit(2) }
    // 兼容三种格式：32 字节原始私钥、64 字节 seed+公钥、48 字节 PKCS#8 DER（16 字节固定头 + 32 字节 seed）
    let pkcs8Header = Data([0x30, 0x2e, 0x02, 0x01, 0x00, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x70, 0x04, 0x22, 0x04, 0x20])
    let seed: Data
    if r.count == 64 { seed = r.prefix(32) }
    else if r.count == 48, r.prefix(16) == pkcs8Header { seed = r.suffix(32) }
    else { seed = r }
    guard seed.count == 32, let key = try? Curve25519.Signing.PrivateKey(rawRepresentation: seed) else {
        fputs("私钥长度不对：\(r.count) 字节\n", stderr); exit(2)
    }
    guard key.publicKey.rawRepresentation.base64EncodedString() == officialPublicKey else {
        fputs("私钥与 App 内置公钥不配对\n", stderr); exit(3)
    }
    return key
}

let args = Array(CommandLine.arguments.dropFirst())
let key = loadKey()
if args == ["--check"] { print("ok"); exit(0) }
for digest in args {
    guard digest.count == 64, digest.allSatisfy(\.isHexDigit) else { fputs("不是 SHA-256 十六进制：\(digest)\n", stderr); exit(1) }
    let sig = try key.signature(for: Data(digest.utf8))
    print(sig.base64EncodedString())
}
