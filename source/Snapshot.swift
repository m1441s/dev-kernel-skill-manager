import SwiftUI
@MainActor func capture(_ m:Store) async {
    if ProcessInfo.processInfo.environment["DK_SCRIPT_REVIEW"]=="yes" {
        await scriptReview(m)
        return
    }
    func wait(_ ms:UInt64) async {try? await Task.sleep(nanoseconds:ms*1000000)}
    for _ in 1...100 {if m.loaded || m.problem != nil {break};await wait(100)}
    guard m.loaded,let window=NSApp.windows.first(where:{$0.isVisible && $0.contentView != nil}),let view=window.contentView else {print("Failed to load",m.problem ?? "window");exit(2)}
    func save(_ name:String,_ dark:Bool) async {
        NSApp.appearance=NSAppearance(named:dark ? .darkAqua:.aqua)
        await wait(750)
        let rect=view.bounds
        let rep=view.bitmapImageRepForCachingDisplay(in:rect)!
        view.cacheDisplay(in:rect,to:rep)
        let output=URL(fileURLWithPath:ProcessInfo.processInfo.environment["DK_SHOTS"]!).appendingPathComponent(name+".png")
        try! rep.representation(using:.png,properties:[:])!.write(to:output)
    }
    precondition(m.skills.filter{$0.origin=="Built-in"}.count==100)
    m.go(.builtin);m.groupToggle(Array(m.visible.filter{$0.category=="Software Engineering"}.prefix(2)))
    precondition(m.selection.count==2)
    await save("Library",false)
    m.query="api-contract";precondition(m.visible.count==1 && m.selection.count==2)
    await save("Filtered",false)
    m.query=""
    if m.targets.contains("Codex") {
        m.target="Codex"
        m.prepare()
        while !m.busy.isEmpty {await wait(80)}
        if m.review != nil {
            await wait(800)
            if let sheet=window.attachedSheet?.contentView {
                let bitmap=sheet.bitmapImageRepForCachingDisplay(in:sheet.bounds)!
                sheet.cacheDisplay(in:sheet.bounds,to:bitmap)
                try! bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:ProcessInfo.processInfo.environment["DK_SHOTS"]!).appendingPathComponent("Review.png"))
                print("PASS review, no writes")
            }
            m.review=nil
            await wait(500)
        }
    }
    m.selectPreset("DEV KERNEL Pro");precondition(m.selection.count==12 && m.chosen.count==12)
    await save("Selection",true)
    m.go(.presets);window.setContentSize(NSSize(width:985,height:650))
    await save("Presets",false)
    m.go(.online);await save("Online",true)
    m.go(.settings);await save("Settings",false)
    m.go(.overview);await save("Overview",true)
    m.go(.online)
    if ProcessInfo.processInfo.environment["DK_LIVE"]=="yes" {
        m.gitQuery="https://github.com/obra/superpowers"
        m.onlineSearch()
        while !m.busy.isEmpty {await wait(80)}
        if let r=m.repos.first {
            m.discover(r.repo)
            while !m.busy.isEmpty {await wait(80)}
            if let entry=m.entries.first(where:{$0.path.contains("verification-before-completion")}) {
                m.preview(entry)
                while !m.busy.isEmpty {await wait(80)}
                if m.remote != nil {await save("GitHub",true);print("PASS live preview")}
            }
        }
        if let error=m.problem {print(error)}
    }
    print("PASS GUI",m.skills.count,"entries",m.selection.count,"selected")
    exit(0)
}



@MainActor func scriptReview(_ m:Store) async {
    func wait(_ ms:UInt64) async {try? await Task.sleep(nanoseconds:ms*1000000)}
    for _ in 1...120 {if m.loaded || m.problem != nil {break};await wait(100)}
    guard m.loaded,let window=NSApp.windows.first(where:{$0.isVisible && $0.contentView != nil}),
          let skill=m.skills.first(where:{$0.agent=="GitHub" && $0.name=="systematic-debugging"}) else {print(m.problem ?? "Missing fixture");exit(2)}
    precondition(skill.eligible && skill.installed.isEmpty && skill.risks.count==2)
    m.go(.all);m.origin="Imported";m.target="Claude Code";m.focus=skill.id
    m.opened=[skill.category];m.toggle(skill)
    m.prepare()
    while !m.busy.isEmpty {await wait(100)}
    await wait(800)
    guard let review=m.review,let sheet=window.attachedSheet?.contentView else {print(m.problem ?? "No sheet");exit(2)}
    precondition(review.risks[skill.name]==skill.risks)
    m.apply(review,approved:false)
    precondition(m.review != nil && m.busy.isEmpty)
    let bitmap=sheet.bitmapImageRepForCachingDisplay(in:sheet.bounds)!
    sheet.cacheDisplay(in:sheet.bounds,to:bitmap)
    try! bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:ProcessInfo.processInfo.environment["DK_SHOTS"]!).appendingPathComponent("ScriptReview.png"))
    print("PASS real package review, both files flagged, unchecked apply blocked")
    exit(0)
}
