import SwiftUI
import AppKit

enum Page:String,CaseIterable,Identifiable {
    case overview="Overview",all="All Skills",builtin="Built-in Library",found="Discovered Skills",installed="Installed Skills",online="Discover Online",presets="Presets",settings="Settings"
    var id:String {rawValue}
    var symbol:String {
        switch self {
        case .overview:return "square.grid.2x2"
        case .all:return "square.stack.3d.up"
        case .builtin:return "shippingbox"
        case .found:return "folder"
        case .installed:return "checkmark.seal"
        case .online:return "globe"
        case .presets:return "slider.horizontal.3"
        case .settings:return "gearshape"
        }
    }
}
struct Skill:Decodable,Identifiable {
    let risks:[String:String]
    let id,name,desc,category,agent,origin,digest,issue,state,path,installed,author,license,compat,dependencies,version,url,commit,markdown:String
    var title:String {name.replacingOccurrences(of:"-",with:" ").capitalized.replacingOccurrences(of:"Devkernel",with:"DEV KERNEL").replacingOccurrences(of:"Ultron",with:"ULTRON").replacingOccurrences(of:"Api ",with:"API ")}
    var eligible:Bool {issue.isEmpty && !digest.isEmpty}
}
struct Repo:Decodable,Identifiable {
    let repo,license,updated,desc:String
    let stars:Int
    var id:String {repo}
}
struct Entry:Decodable,Identifiable {
    let path,commit:String
    var category:String
    var id:String {path}
}
struct Remote:Decodable {
    let name,repo,path,commit,license,category,author,desc,markdown:String
    let risks:[String:String]
    let files:[String]
    let size:Int
}
struct Reply:Decodable {
    var skills:[Skill]?
    var categories,targets,agents:[String]?
    var presets:[String:[String]]?
    var message,error,destination,token:String?
    var risks:[String:[String:String]]?
    var changes:[String:String]?
    var repos:[Repo]?
    var paths:[Entry]?
    var preview:Remote?
}
struct Review:Identifiable {
    let id=UUID()
    let agent:String
    let dest:String
    let changes:[String:String]
    let risks:[String:[String:String]]
    let chosen:[String:String]
}
enum Engine {
    static func run(_ input:Data) throws -> Reply {
        let p=Process(),output=Pipe(),pipe=Pipe()
        p.executableURL=Bundle.main.executableURL!.deletingLastPathComponent().appendingPathComponent("LibraryEngine")
        p.standardInput=pipe;p.standardOutput=output
        try p.run()
        try pipe.fileHandleForWriting.write(contentsOf:input)
        try pipe.fileHandleForWriting.close()
        let data=output.fileHandleForReading.readDataToEndOfFile()
        p.waitUntilExit()
        return try JSONDecoder().decode(Reply.self,from:data)
    }
}
@MainActor final class Store:ObservableObject {
    @Published var page:Page? = .all
    @Published var skills:[Skill]=[]; @Published var categories:[String]=[]; @Published var agents:[String]=[]; @Published var targets:[String]=[]
    @Published var presets:[String:[String]]=[:]
    @Published var query=""; @Published var origin="All sources"; @Published var provider="All agents"; @Published var category="All categories"
    @Published var selection=Set<String>(); @Published var opened=Set<String>()
    @Published var focus=""; @Published var target="Codex"; @Published var busy=""; @Published var status=""; @Published var problem:String?
    @Published var review:Review?; @Published var restore:Reply?
    @Published var preset=""; @Published var onlyChecked=false
    @Published var repos:[Repo]=[]; @Published var entries:[Entry]=[]; @Published var remote:Remote?
    @Published var repo=""; @Published var gitQuery=""; @Published var path=""; @Published var gitFilter=""; @Published var gitCategory="All categories"
    @Published var license="All licenses"; @Published var minStars=0; @Published var days=0
    @Published var hasSearched=false; @Published var loaded=false
    var custom:[String]=[]
    var chosen:[Skill] {skills.filter{selection.contains($0.id)}}
    var payload:[String:String] {Dictionary(uniqueKeysWithValues:chosen.map{($0.id,$0.digest)})}
    var visible:[Skill] {
        skills.filter { s in
            if onlyChecked && !selection.contains(s.id) {return false}
            switch page {
            case .builtin:if s.origin != "Built-in" {return false}
            case .found:if s.origin != "Discovered" {return false}
            case .installed:if !s.installed.hasPrefix("Managed · ") {return false}
            default:break
            }
            return (origin=="All sources" || origin==s.origin) && (provider=="All agents" || provider==s.agent) && (category=="All categories" || category==s.category) &&
            (query.isEmpty || [s.name,s.title,s.desc,s.category,s.agent,s.author,s.state,s.path].joined(separator:" ").localizedCaseInsensitiveContains(query))
        }
    }
    var filteredRepos:[Repo] {
        let cutoff=String(ISO8601DateFormatter().string(from:Date().addingTimeInterval(-86400*Double(days))).prefix(10))
        return repos.filter { (license=="All licenses" || license==$0.license) && $0.stars>=minStars && (days==0 || $0.updated>=cutoff) }
    }
    func clearFilters() {
        query="";origin="All sources";provider="All agents";category="All categories";onlyChecked=false
    }
    func go(_ p:Page) {
        clearFilters();status="";page=p
    }
    func groupToggle(_ rows:[Skill]) {
        let ids=Set(rows.filter(\.eligible).map(\.id))
        if ids.isSubset(of:selection) { selection.subtract(ids) } else { selection.formUnion(ids) }
    }
    func toggle(_ s:Skill) {
        guard s.eligible else{return}
        selection.formSymmetricDifference([s.id])
    }
    func request(_ op:String,_ body:[String:Any]=[:],_ label:String="Loading…",done:@escaping (Reply)->Void) {
        guard busy.isEmpty else{return}
        var args=body;args["op"]=op;args["custom"]=custom
        guard let data=try? JSONSerialization.data(withJSONObject:args) else {problem="Unable to prepare request";return}
        busy=label
        Task {
            do {
                let r=try await Task.detached(priority:.userInitiated){try Engine.run(data)}.value
                busy=""
                if let error=r.error {problem=error;if op=="apply" {scan()};return}
                if let message=r.message {status=message}
                done(r)
            } catch {busy="";problem="The local engine could not finish. "+error.localizedDescription}
        }
    }
    func sync(_ r:Reply) {
        skills=r.skills ?? [];categories=r.categories ?? [];targets=r.targets ?? [];agents=r.agents ?? [];presets=r.presets ?? [:]
        selection.formIntersection(skills.filter(\.eligible).map(\.id))
        if !targets.contains(target) {target=targets.first ?? "Manual export"}
        if !loaded {
            focus="builtin:api-contract"
            opened=["Software Engineering"]
        }
        loaded=true
    }
    func scan() {request("scan",[:],"Scanning…"){self.sync($0)}}
    func directory(export:Bool) {
        let dlg=NSOpenPanel();dlg.canChooseDirectories=true;dlg.canChooseFiles=false;dlg.canCreateDirectories=export
        dlg.prompt=export ? "Export here":"Add folder"
        if dlg.runModal() == .OK,let p=dlg.url?.path {
            if export { request("export",["parent":p,"chosen":payload],"Exporting…"){r in self.problem=r.message} }
            else if !custom.contains(p) {
                custom.append(p)
                request("scan",[:],"Scanning…"){self.sync($0);self.go(.all);self.origin="Imported"}
            }
        }
    }
    func selectPreset(_ name:String) {
        let ids=Set(presets[name] ?? [])
        selection=ids.intersection(skills.filter(\.eligible).map(\.id))
        preset=name;go(.all);onlyChecked=true;opened=Set(chosen.map(\.category));focus=chosen.first?.id ?? ""
        status=ids.count>selection.count ? "\(name) · \(ids.count-selection.count) unavailable":""
    }
    func savePreset(_ name:String,reset:Bool) {
        request("preset",["name":name,"ids":Array(selection),"reset":reset]) {r in self.sync(r);self.status="Updated "+name}
    }
    func prepare() {
        if !targets.contains(target) {directory(export:true);return}
        let ids=payload,a=target
        request("review",["chosen":ids,"agent":a],"Checking changes…"){r in
            self.review=Review(agent:a,dest:r.destination ?? "",changes:r.changes ?? [:],risks:r.risks ?? [:],chosen:ids)
        }
    }
    func apply(_ v:Review,approved:Bool) {
        guard v.risks.isEmpty || approved else{return}
        review=nil
        request("apply",["chosen":v.chosen,"agent":v.agent,"changes":v.changes,"approvedRisks":approved ? v.risks:[:]],"Installing…"){r in
            self.selection.subtract(v.chosen.keys);self.onlyChecked=false;self.scan()
        }
    }
    func onlineSearch() {
        repo="";remote=nil;entries=[];repos=[];hasSearched=false
        request("search",["q":gitQuery],"Searching GitHub…"){r in
            self.repos=r.repos ?? [];self.hasSearched=true
        }
    }
    func discover(_ name:String) {
        remote=nil;path="";entries=[];gitFilter="";gitCategory="All categories"
        request("discover",["repo":name],"Checking SKILL.md files…"){r in self.repo=name;self.entries=r.paths ?? []}
    }
    func preview(_ e:Entry) {
        remote=nil;path=e.path
        request("preview",["repo":repo,"path":path,"commit":e.commit],"Checking package…"){r in self.remote=r.preview;if let idx=self.entries.firstIndex(where:{$0.path==e.path}),let cat=r.preview?.category {self.entries[idx].category=cat;if self.gitCategory != "All categories" && self.gitCategory != cat {self.gitCategory="All categories"}}}
    }
    func importRemote(_ item:Remote) {
        request("import",["repo":item.repo,"path":item.path,"commit":item.commit],"Verifying and importing…"){r in
            self.go(.all);self.status=r.message ?? "";self.origin="Imported";self.opened=Set(self.categories);self.scan()
        }
    }
}
