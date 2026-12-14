import SwiftUI
import AppKit

enum Theme {
    static let ink=Color(nsColor:.labelColor)
    static let muted=Color(nsColor:NSColor(name:nil){ a in a.bestMatch(from:[.darkAqua,.aqua]) == .darkAqua ? NSColor(white:0.76,alpha:1) : NSColor(white:0.36,alpha:1) })
    static let teal=Color(nsColor:NSColor(name:nil){ a in a.bestMatch(from:[.darkAqua,.aqua]) == .darkAqua ? NSColor(red:0.38,green:0.84,blue:0.8,alpha:1) : NSColor(red:0.0,green:0.39,blue:0.39,alpha:1) })
    static let pane=Color(nsColor:.controlBackgroundColor)
    static let back=Color(nsColor:NSColor(name:nil){ a in a.bestMatch(from:[.darkAqua,.aqua]) == .darkAqua ? NSColor(white:0.115,alpha:1) : NSColor(white:0.956,alpha:1) })
    static let rail=Color(nsColor:NSColor(name:nil){ a in a.bestMatch(from:[.darkAqua,.aqua]) == .darkAqua ? NSColor(red:0.14,green:0.155,blue:0.17,alpha:1) : NSColor(red:0.895,green:0.92,blue:0.93,alpha:1) })
    static let active=teal.opacity(0.12)
    static let symbols=["chevron.left.forwardslash.chevron.right","sparkles","paintpalette","lock.shield","briefcase","chart.bar","pencil.line","graduationcap","server.rack","checklist","folder"]
    static let hues:[Color]=[.blue,.purple,.pink,.green,.orange,.indigo,.teal,.brown,.cyan,.mint,.gray]
}
struct Badge:View {
    let idx:Int
    var size:CGFloat=32
    var body:some View {
        Image(systemName:Theme.symbols[idx%11]).font(.system(size:size*0.5,weight:.semibold))
            .foregroundStyle(Theme.hues[idx%11])
            .frame(width:size,height:size).background(Theme.hues[idx%11].opacity(0.13),in:RoundedRectangle(cornerRadius:size*0.27))
            .accessibilityHidden(true)
    }
}
struct Choice:View {
    let title:String
    let on:Bool
    var partial=false
    let action:()->Void
    var body:some View {
        Button(action:action){
            Image(systemName:partial ? "minus.square.fill" : on ? "checkmark.square.fill":"square")
                .font(.system(size:16,weight:.medium)).foregroundStyle(partial || on ? Theme.teal : Theme.muted)
                .frame(width:24,height:26).contentShape(Rectangle())
        }.buttonStyle(.plain).accessibilityLabel(title).accessibilityValue(partial ? "Partially selected":on ? "Selected":"Not selected")
    }
}
struct Field:View {
    let key:String
    let value:String
    init(_ key:String,_ value:String) {self.key=key;self.value=value}
    var body:some View {
        VStack(alignment:.leading,spacing:4) {
            Text(key).font(.subheadline.weight(.medium)).foregroundStyle(Theme.muted)
            Text(value.isEmpty ? "Not specified":value).textSelection(.enabled).fixedSize(horizontal:false,vertical:true)
        }.frame(maxWidth:.infinity,alignment:.leading)
    }
}
struct Panel<Content:View>:View {
    @ViewBuilder var content:()->Content
    var body:some View {VStack(spacing:0,content:content).background(Theme.pane,in:RoundedRectangle(cornerRadius:14))}
}
struct FinderField:View {
    let title:String
    @Binding var text:String
    @FocusState var focused:Bool
    var body:some View {
        HStack(spacing:8) {
            Image(systemName:"magnifyingglass").foregroundStyle(Theme.muted)
            TextField(title,text:$text).textFieldStyle(.plain).focused($focused).accessibilityLabel(title)
            if !text.isEmpty {Button{ text="" }label:{Image(systemName:"xmark.circle.fill")}.buttonStyle(.plain).accessibilityLabel("Clear search")}
        }.padding(.horizontal,10).frame(height:32).background(Theme.pane,in:RoundedRectangle(cornerRadius:9))
        .overlay(RoundedRectangle(cornerRadius:9).stroke(focused ? Theme.teal:Theme.muted.opacity(0.25),lineWidth:focused ? 2:1))
        .background(Button("Find"){focused=true}.keyboardShortcut("f").opacity(0).accessibilityHidden(true))
    }
}
struct LibraryView:View {
    @ObservedObject var m:Store
    @Environment(\.accessibilityReduceMotion) var reduced
    var matches:[Skill] {m.visible}
    var body:some View {
        let rows=matches
        let groups=Dictionary(grouping:rows,by:{$0.category})
        let selected=rows.filter{m.selection.contains($0.id)}.count
        VStack(spacing:0) {
            HStack(alignment:.firstTextBaseline){
                Text(m.page?.rawValue ?? "All Skills").font(.system(size:24,weight:.bold)).minimumScaleFactor(0.74).lineLimit(1)
                Text("\(rows.count)").font(.title3.weight(.medium)).foregroundStyle(Theme.muted)
                Spacer()
                Button("Expand All"){m.opened=Set(m.categories)}.buttonStyle(.plain).foregroundStyle(Theme.teal)
                Button("Collapse All"){m.opened.removeAll()}.buttonStyle(.plain).foregroundStyle(Theme.teal).disabled(!m.query.isEmpty)
            }.font(.system(size:12)).padding(.bottom,16)
            HStack {
                FinderField(title:"Search skills",text:$m.query)
                Menu {
                    if m.page == .all {
                        Picker("Source",selection:$m.origin){ForEach(["All sources","Built-in","Discovered","Imported"],id:\.self){Text($0)}}
                    }
                    Picker("Agent",selection:$m.provider){ForEach(["All agents"]+Array(Set(m.skills.map(\.agent))).sorted(),id:\.self){Text($0)}}
                    Picker("Category",selection:$m.category){ForEach(["All categories"]+m.categories,id:\.self){Text($0)}}
                    Button("Reset filters"){m.clearFilters()}
                }label:{Label("Filter",systemImage:"line.3.horizontal.decrease.circle")}.fixedSize().controlSize(.large)
            }.padding(.bottom,12)
            if m.origin != "All sources" || m.category != "All categories" || m.provider != "All agents" || m.onlyChecked {
                HStack {
                    Text(([m.origin,m.provider,m.category].filter{!$0.hasPrefix("All ")}+(m.onlyChecked ? ["Selected skills"]:[])).joined(separator:" · ")).lineLimit(1)
                    Spacer();Button("Show all"){m.clearFilters()}.buttonStyle(.link)
                }.padding(.bottom,12)
            }
            if m.page == .installed {
                Text("Verified against this app’s installation history. Other copies appear in Discovered Skills.").font(.subheadline).foregroundStyle(Theme.muted).padding(.bottom,10)
            }
            ScrollView {
                LazyVStack(spacing:10) {
                    if rows.isEmpty {Text(m.loaded ? "No skills match this view. Try another source or clear the filters.":"Reading local skills…").foregroundStyle(Theme.muted).padding(32)}
                    ForEach(m.categories,id:\.self){cat in
                        if let list=groups[cat] {group(cat,list)}
                    }
                }.padding(.bottom,16)
            }
            HStack {
                Button {m.onlyChecked.toggle()}label:{
                    Text("\(m.selection.count) selected in total"+(selected<m.selection.count ? " · \(m.selection.count-selected) hidden":""))
                        .fontWeight(.medium).monospacedDigit()
                }.buttonStyle(.plain).help("Show only checked skills in this view")
                Spacer()
                Button("Clear"){m.selection.removeAll();m.onlyChecked=false}.buttonStyle(.link).disabled(m.selection.isEmpty)
            }.padding(.vertical,12)
        }.padding(.horizontal,20).padding(.top,20)
    }
    func group(_ cat:String,_ list:[Skill])->some View {
        let ids=Set(list.filter(\.eligible).map(\.id))
        let n=m.selection.intersection(ids).count
        let expanded=m.opened.contains(cat) || !m.query.isEmpty
        return Panel {
            HStack(spacing:8) {
                Button {
                    withAnimation(reduced ? nil:.easeOut(duration:0.16)){
                        if !m.query.isEmpty {return}
                        else {m.opened.formSymmetricDifference([cat])}
                    }
                }label:{
                    HStack(spacing:12){
                        Badge(idx:m.categories.firstIndex(of:cat) ?? 10)
                        Text(cat).font(.system(size:14,weight:.semibold)).lineLimit(2)
                        Spacer()
                        Text(n>0 ? "\(n)/\(list.count) shown" : "\(list.count)").monospacedDigit().foregroundStyle(Theme.muted)
                        Image(systemName:"chevron.right").font(.caption.bold()).rotationEffect(.degrees(expanded ? 90:0)).foregroundStyle(Theme.muted)
                    }.contentShape(Rectangle())
                }.buttonStyle(.plain).accessibilityValue(expanded ? "Expanded":"Collapsed")
                Choice(title:"Select visible "+cat,on:n>0 && n==ids.count,partial:n>0 && n<ids.count){m.groupToggle(list)}.disabled(ids.isEmpty)
            }.padding(.horizontal,12).frame(minHeight:54)
            if expanded {
                ForEach(list){s in
                    Divider().padding(.leading,52)
                    HStack(spacing:8) {
                        Button {m.focus=s.id}label:{
                            VStack(alignment:.leading,spacing:4) {
                                Text(s.title).fontWeight(.medium).lineLimit(1)
                                Text([s.agent=="Built-in" ? s.origin:s.origin+" · "+s.agent,s.state=="Unique" ? "":s.state].filter{!$0.isEmpty}.joined(separator:"   ·   "))
                                    .font(.subheadline).foregroundStyle(Theme.muted).lineLimit(1)
                            }.frame(maxWidth:.infinity,alignment:.leading).contentShape(Rectangle())
                        }.buttonStyle(.plain)
                        Choice(title:"Select "+s.title,on:m.selection.contains(s.id)){m.toggle(s)}.disabled(!s.eligible)
                    }.padding(.leading,56).padding(.trailing,12).frame(height:54)
                    .background(m.focus==s.id ? Theme.active:Color.clear)
                }
            }
        }.clipShape(RoundedRectangle(cornerRadius:14))
    }
}
struct Inspector:View {
    @ObservedObject var m:Store
    let s:Skill
    @State var details=false
    var body:some View {
        ScrollView {
            VStack(alignment:.leading,spacing:18) {
                HStack {
                    Badge(idx:m.categories.firstIndex(of:s.category) ?? 10,size:46)
                    Spacer()
                    Button(m.selection.contains(s.id) ? "Deselect":"Select"){m.toggle(s)}.disabled(!s.eligible)
                }
                VStack(alignment:.leading,spacing:8) {
                    Text(s.title).font(.title.bold()).textSelection(.enabled)
                    Text(s.desc.isEmpty ? "No description provided.":s.desc).lineSpacing(3).textSelection(.enabled)
                    if !s.issue.isEmpty {Text(s.issue).foregroundStyle(.orange)}
                }
                Picker("Category",selection:Binding(get:{s.category},set:{cat in m.request("category",["id":s.id,"category":cat]){m.sync($0)}})){
                    ForEach(m.categories,id:\.self){Text($0)}
                }.labelsHidden().accessibilityLabel("Change category")
                Divider()
                if s.state.contains("Conflict") {
                    VStack(alignment:.leading,spacing:6){
                        Label("Different version found",systemImage:"exclamationmark.triangle").font(.headline)
                        Text("Same name, different files in "+conflicts+". Review before replacing.").fixedSize(horizontal:false,vertical:true)
                    }.padding(12).background(Color.orange.opacity(0.14),in:RoundedRectangle(cornerRadius:10))
                }
                RiskList(files:s.risks,manifest:s.path)
                Field("Installation",installation)
                Field("Source",s.url.isEmpty ? s.agent : s.url)
                HStack(alignment:.top){Field("Author",s.author);Field("License",s.license)}
                Field("Compatibility",s.compat)
                Field("Dependencies",s.dependencies)
                Divider()
                DisclosureGroup("Technical details",isExpanded:$details){
                    VStack(alignment:.leading,spacing:16) {
                        Field("File",s.path);Field("SHA-256",s.digest)
                        if !s.commit.isEmpty {Field("Git commit",s.commit)}
                        Field("Version",s.version)
                        Text(s.markdown).font(.system(.caption,design:.monospaced)).textSelection(.enabled)
                    }.padding(.top,12)
                }
            }.padding(24).frame(maxWidth:.infinity,alignment:.leading)
        }.background(Theme.pane)
    }
    var conflicts:String {
        let others=m.skills.filter{$0.name.lowercased()==s.name.lowercased() && $0.digest != s.digest}.map(\.agent)
        return Set(others).sorted().joined(separator:", ")
    }
    var installation:String {
        let matches=m.skills.filter{!$0.installed.isEmpty && !$0.digest.isEmpty && $0.digest==s.digest}.map(\.installed)
        if s.installed.hasPrefix("Managed · ") {return s.installed}
        if !s.installed.isEmpty {return "Discovered in "+s.installed+" · Activation unknown"}
        return matches.isEmpty ? "This version is not installed":Set(matches).sorted().joined(separator:", ")
    }
}
struct Library:View {
    @ObservedObject var m:Store
    var body:some View {
        VStack(spacing:0) {
            GeometryReader {g in
                HStack(spacing:0) {
                    LibraryView(m:m)
                    Divider()
                    Group {
                        let rows=m.visible
                        if let s=rows.first(where:{$0.id==m.focus}) ?? rows.first {
                            Inspector(m:m,s:s).id(s.id)
                        } else {Text("Select a skill to view its details.").foregroundStyle(Theme.muted).padding()}
                    }.frame(width:max(264,min(g.size.width*0.39,425)))
                }
            }
            Divider()
            HStack(spacing:12) {
                Picker("Send to",selection:$m.target){
                    ForEach(["Codex","Claude Code","OpenCode","Antigravity","Chatbox","Hermes","Manual export"],id:\.self){Text($0)}
                }.fixedSize()
                Spacer()
                let direct=m.targets.contains(m.target)
                if direct {Button("Export…"){m.directory(export:true)}.disabled(m.selection.isEmpty)}
                Button(direct ? "Review selection…":"Export selection…"){m.prepare()}
                    .buttonStyle(.borderedProminent).disabled(m.selection.isEmpty).keyboardShortcut(.return,modifiers:.command)
            }.controlSize(.large).padding(.vertical,12).padding(.horizontal,20)
        }
    }
}
struct Online:View {
    @ObservedObject var m:Store
    @State var confirm=false
    var body:some View {
        VStack(alignment:.leading,spacing:16) {
            Text("Discover Online").font(.largeTitle.bold())
            HStack {
                FinderField(title:"Search GitHub or paste a public repository URL",text:$m.gitQuery).onSubmit{m.onlineSearch()}
                Button("Search"){m.onlineSearch()}.buttonStyle(.borderedProminent).controlSize(.large)
            }
            if m.repo.isEmpty {
                HStack {
                    Picker("License",selection:$m.license){ForEach(["All licenses","MIT","Apache-2.0","BSD-2-Clause","BSD-3-Clause","CC0-1.0"],id:\.self){Text($0)}}
                    Picker("Stars",selection:$m.minStars){ForEach([0,10,100,1000,10000],id:\.self){Text($0==0 ? "Any":"\($0)+").tag($0)}}
                    Picker("Updated",selection:$m.days){ForEach([0,7,30,90,365],id:\.self){Text($0==0 ? "Any time":"Last \($0) days").tag($0)}}
                }
                if m.filteredRepos.isEmpty {
                    VStack(spacing:12){
                        Image(systemName:"globe").font(.system(size:46)).foregroundStyle(Theme.teal)
                        Text(m.hasSearched ? "No matching repositories":"Find skills on GitHub").font(.title2.bold())
                        Text(m.hasSearched ? "Try fewer filters or paste a repository URL.":"Open a repository to verify its SKILL.md files. Importing saves an inactive copy for review.")
                            .foregroundStyle(Theme.muted).multilineTextAlignment(.center).frame(maxWidth:400)
                        if !m.hasSearched {Button("Try obra/superpowers"){m.gitQuery="https://github.com/obra/superpowers";m.onlineSearch()}}
                    }.frame(maxWidth:.infinity,maxHeight:.infinity)
                } else {
                    Text("Open a repository to check its skill files and licenses.").foregroundStyle(Theme.muted)
                    ScrollView {Panel {
                        ForEach(m.filteredRepos){r in
                            Button{m.discover(r.repo)}label:{
                                HStack {
                                    VStack(alignment:.leading,spacing:6) {
                                        Text(r.repo).font(.headline)
                                        Text(r.desc).lineLimit(2)
                                        Text("\(r.license)    ·    \(r.stars) stars    ·    Updated \(r.updated)").foregroundStyle(Theme.muted)
                                    }
                                    Spacer();Image(systemName:"chevron.right")
                                }.padding(16).contentShape(Rectangle())
                            }.buttonStyle(.plain)
                            Divider()
                        }
                    }}
                }
            } else {
                HStack {
                    Button{m.repo=""}label:{Label("Results",systemImage:"chevron.left")}
                    Text(m.repo).font(.headline)
                    Spacer();Text("\(m.entries.count) manifests")
                }
                HStack(alignment:.top,spacing:20){
                    VStack{
                        FinderField(title:"Filter package paths",text:$m.gitFilter)
                        Picker("Category",selection:$m.gitCategory){ForEach(["All categories"]+m.categories,id:\.self){Text($0)}}.help("Estimated from repository paths until preview")
                        ScrollViewReader { proxy in
                        ScrollView {
                            Panel {
                                ForEach(m.entries.filter{ (m.gitCategory=="All categories" || $0.category==m.gitCategory) && (m.gitFilter.isEmpty || $0.path.localizedCaseInsensitiveContains(m.gitFilter)) }){e in
                                    Button{m.preview(e)}label:{
                                        VStack(alignment:.leading){Text(e.path).lineLimit(3);Text(e.category).font(.caption).foregroundStyle(Theme.muted)}.padding(12).frame(maxWidth:.infinity,alignment:.leading).contentShape(Rectangle())
                                    }.buttonStyle(.plain).background(m.path==e.path ? Theme.teal.opacity(0.19):Color.clear).id(e.path)
                                    .accessibilityAddTraits(m.path==e.path ? .isSelected:[])
                                    Divider()
                                }
                            }
                        }
                        .onChange(of:m.path){key in proxy.scrollTo(key,anchor:.center)}
                        .onChange(of:m.remote?.name){_ in proxy.scrollTo(m.path,anchor:.center)}
                        }
                    }.frame(minWidth:220,maxWidth:360)
                    ScrollView {
                        VStack(alignment:.leading,spacing:14){
                            if let r=m.remote {
                                Text(r.name).font(.title2.bold())
                                Field("Package",r.path)
                                Text(r.desc)
                                Field("Author",r.author);Field("License",r.license);Field("Category",r.category)
                                Field("Commit",r.commit)
                                Text("\(r.files.count) files · \(r.size) bytes").fontWeight(.medium)
                                RiskList(files:r.risks,manifest:nil)
                                Button("Import for review…"){confirm=true}.buttonStyle(.borderedProminent)
                                DisclosureGroup("Package files"){Text(r.files.joined(separator:"\n")).textSelection(.enabled)}
                                Divider()
                                Text(r.markdown).textSelection(.enabled)
                            } else {
                                Text(m.entries.isEmpty ? "No SKILL.md files found.":"Choose a skill to verify its license and preview the package.").foregroundStyle(Theme.muted)
                            }
                        }.frame(maxWidth:.infinity,alignment:.leading).padding(20)
                    }.background(Theme.pane,in:RoundedRectangle(cornerRadius:14))
                }
            }
        }.padding(24).frame(maxWidth:.infinity,maxHeight:.infinity,alignment:.topLeading)
        .alert("Import an inactive copy?",isPresented:$confirm){
            Button("Cancel",role:.cancel){}
            Button("Import"){if let r=m.remote {m.importRemote(r)}}
        }message:{Text("Files will be checked again. Review the instructions and supporting files before installing.")}
    }
}
struct Secondary:View {
    @ObservedObject var m:Store
    @AppStorage("appearance") var appearance="System"
    @State var editing=""
    @State var resetting=false
    var body:some View {
        ScrollView {
            VStack(alignment:.leading,spacing:20){
                Text(m.page?.rawValue ?? "").font(.largeTitle.bold())
                if m.page == .overview {
                    Text("Browse \(m.skills.count) skill files across \(m.agents.count) detected agents and the local library.").foregroundStyle(Theme.muted)
                    Panel {
                        link(.builtin,m.skills.filter{$0.origin=="Built-in"}.count)
                        link(.found,m.skills.filter{$0.origin=="Discovered"}.count)
                        link(.installed,m.skills.filter{$0.installed.hasPrefix("Managed · ")}.count)
                        link(.online,nil)
                    }
                    Text("Detected agents").font(.title2.bold())
                    Panel {
                        if m.agents.isEmpty {Text("No agents found. You can still export built-in skills.").padding(16)}
                        ForEach(m.agents,id:\.self){a in
                            HStack {
                                Label(a,systemImage:"desktopcomputer")
                                Spacer()
                                Text(m.targets.contains(a) ? "Direct install":"Manual export").foregroundStyle(Theme.muted)
                            }.padding(14)
                            Divider()
                        }
                    }
                } else if m.page == .presets {
                    Text("Choose a preset to replace your selection. You can edit the checks before reviewing.").foregroundStyle(Theme.muted)
                    Panel {
                        ForEach(m.presets.keys.sorted(),id:\.self){p in
                            HStack(spacing:12) {
                                Image(systemName:"rectangle.stack").foregroundStyle(Theme.teal)
                                Button(p){m.selectPreset(p)}.font(.headline).buttonStyle(.plain)
                                Spacer()
                                Text("\(m.presets[p]?.count ?? 0) skills").foregroundStyle(Theme.muted)
                                Button("Select"){m.selectPreset(p)}
                                Menu {
                                    Button("Replace with \(m.selection.count) selected skills…"){resetting=false;editing=p}.disabled(m.selection.isEmpty)
                                    Button("Reset preset…"){resetting=true;editing=p}
                                }label:{Image(systemName:"ellipsis.circle")}.menuStyle(.borderlessButton).menuIndicator(.hidden).fixedSize().accessibilityLabel("Edit "+p)
                            }.padding(14)
                            Divider()
                        }
                    }
                } else {
                    Panel {
                        HStack {Text("Appearance");Spacer();Picker("Appearance",selection:$appearance){
                            ForEach(["System","Light","Dark"],id:\.self){Text($0)}
                        }.labelsHidden().pickerStyle(.segmented).fixedSize()}.padding(18)
                        Divider()
                        HStack {Text("Scan locations");Spacer();Button("Add folder…"){m.directory(export:false)}}.padding(18)
                        Text("Custom folders are included until you quit. Only add trusted skill folders.").foregroundStyle(Theme.muted).frame(maxWidth:.infinity,alignment:.leading).padding(.horizontal,18).padding(.bottom,16)
                    }
                    Text("Installation history").font(.title2.bold())
                    Panel {
                        HStack{
                            Text("Restore the most recent installation, one skill at a time.").fixedSize(horizontal:false,vertical:true)
                            Spacer()
                            Button("Roll back…"){m.request("undo"){m.restore=$0}}
                        }.padding(18)
                    }
                    Text("GitHub access").font(.title2.bold())
                    Text("Discover Online uses public GitHub requests. The library stays local. Imported packages remain inactive until you review and install them.").foregroundStyle(Theme.muted)
                    Text("DEV KERNEL Skill Manager 0.2.1").foregroundStyle(Theme.muted)
                }
            }.frame(maxWidth:800,alignment:.leading).padding(32).frame(maxWidth:.infinity)
        }.alert(resetting ? "Restore default preset?":"Replace preset with current selection?",isPresented:Binding(get:{!editing.isEmpty},set:{if !$0 {editing=""}})){
            Button("Cancel",role:.cancel){}
            Button("Confirm"){m.savePreset(editing,reset:resetting)}
        }message:{Text(editing)}
    }
    func link(_ page:Page,_ value:Int?)->some View {
        Button{m.go(page)}label:{
            HStack{
                Label(page.rawValue,systemImage:page.symbol)
                Spacer()
                if let value {Text("\(value)").monospacedDigit()}
                Image(systemName:"chevron.right").foregroundStyle(Theme.muted)
            }.padding(16).contentShape(Rectangle())
        }.buttonStyle(.plain)
    }
}
struct RailButton:View {
    let page:Page
    let selected:Bool
    let action:()->Void
    @State var hovering=false
    var body:some View {
        Button(action:action){
            HStack(spacing:10){
                Image(systemName:page.symbol).frame(width:20).font(.system(size:15,weight:.medium)).foregroundStyle(selected ? Theme.teal:Theme.muted)
                Text(page.rawValue).font(.system(size:13.5,weight:selected ? .semibold:.regular))
                Spacer(minLength:0)
            }.padding(.horizontal,10).frame(height:37).contentShape(Rectangle())
            .background(selected ? Theme.teal.opacity(0.15) : hovering ? Theme.ink.opacity(0.065):Color.clear,in:RoundedRectangle(cornerRadius:9))
        }.buttonStyle(.plain).accessibilityAddTraits(selected ? .isSelected:[]).onHover{hovering=$0}
    }
}
@MainActor func applyAppearance(_ name:String) {
    NSApp.appearance=name=="System" ? nil : NSAppearance(named:name=="Dark" ? .darkAqua:.aqua)
}
struct Shell:View {
    @ObservedObject var m:Store
    @AppStorage("appearance") var appearance="System"
    var body:some View {
        HStack(spacing:0) {
            VStack(alignment:.leading,spacing:0) {
                HStack(spacing:8) {
                    Image(nsImage:NSApplication.shared.applicationIconImage).resizable().frame(width:44,height:44)
                    VStack(alignment:.leading,spacing:2){
                        Text("Skill Manager").font(.system(size:15,weight:.bold))
                        Text("DEV KERNEL").font(.system(size:10,weight:.semibold)).tracking(1.2).foregroundStyle(Theme.muted)
                    }
                }.padding(.horizontal,4).padding(.vertical,22)
                ForEach(Page.allCases){p in
                    if p == .all || p == .online {Divider().padding(.horizontal,8).padding(.vertical,12)}
                    if p == .settings {Spacer();Divider().padding(8)}
                    RailButton(page:p,selected:m.page==p){m.go(p)}
                }
                Button{m.scan()}label:{
                    Label("Scan folders",systemImage:"arrow.clockwise").frame(maxWidth:.infinity)
                }.controlSize(.large).padding(.top,16).padding(.bottom,18).keyboardShortcut("r")
            }.padding(.horizontal,12).frame(width:206).background(Theme.rail)
            Rectangle().fill(Theme.ink.opacity(0.09)).frame(width:1).background(Theme.rail)
            VStack(spacing:0){
                switch m.page {
                case .online:Online(m:m)
                case .overview,.presets,.settings:Secondary(m:m)
                default:Library(m:m)
                }
                if !m.busy.isEmpty || !m.status.isEmpty {
                    HStack {
                        if !m.busy.isEmpty {ProgressView().controlSize(.small)}
                        Text(m.busy.isEmpty ? m.status:m.busy).lineLimit(2)
                        Spacer()
                        if m.busy.isEmpty {Button{m.status=""}label:{Image(systemName:"xmark")}.buttonStyle(.plain).accessibilityLabel("Dismiss")}
                    }.padding(8).background(Theme.active)
                }
            }.frame(maxWidth:.infinity,maxHeight:.infinity).background(Theme.back)
        }.navigationTitle("Skill Manager")

        .frame(minWidth:960,minHeight:600)
        .tint(Theme.teal)
        .onChange(of:appearance){applyAppearance($0)}
        .onAppear{applyAppearance(appearance)}
        .disabled(!m.busy.isEmpty)
        .onAppear{if !m.loaded && m.busy.isEmpty {m.scan()}}
        .alert("Skill Manager",isPresented:Binding(get:{m.problem != nil},set:{if !$0 {m.problem=nil}})){
            Button("OK"){m.problem=nil}
        }message:{Text(m.problem ?? "")}
        .alert("Roll back installation?",isPresented:Binding(get:{m.restore != nil},set:{if !$0 {m.restore=nil}}),presenting:m.restore){r in
            Button("Cancel",role:.cancel){}
            Button("Roll back"){m.request("restore",["token":r.token ?? ""]){_ in m.scan()}}
        }message:{r in Text(r.message ?? "")}
        .sheet(item:$m.review){review in
            InstallationReview(m:m,review:review).id(review.id)
        }
    }
}

@MainActor final class AppDelegate:NSObject, NSApplicationDelegate {
    var window:NSWindow!
    let model=Store()
    func applicationDidFinishLaunching(_ notification:Notification){
        let main=NSMenu()
        let app=NSMenu()
        let host=main.addItem(withTitle:"Skill Manager",action:nil,keyEquivalent:"")
        host.submenu=app
        app.addItem(withTitle:"About Skill Manager",action:#selector(NSApplication.orderFrontStandardAboutPanel(_:)),keyEquivalent:"")
        app.addItem(.separator())
        app.addItem(withTitle:"Hide Skill Manager",action:#selector(NSApplication.hide(_:)),keyEquivalent:"h")
        app.addItem(withTitle:"Quit Skill Manager",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
        let edit=NSMenu(title:"Edit")
        main.addItem(withTitle:"Edit",action:nil,keyEquivalent:"").submenu=edit
        for (title,key,action) in [("Undo","z","undo:"),("Cut","x","cut:"),("Copy","c","copy:"),("Paste","v","paste:"),("Select All","a","selectAll:")] {
            edit.addItem(withTitle:title,action:NSSelectorFromString(action),keyEquivalent:key)
        }
        let win=NSMenu(title:"Window")
        main.addItem(withTitle:"Window",action:nil,keyEquivalent:"").submenu=win
        win.addItem(withTitle:"Minimize",action:#selector(NSWindow.performMiniaturize(_:)),keyEquivalent:"m")
        win.addItem(withTitle:"Close",action:#selector(NSWindow.performClose(_:)),keyEquivalent:"w")
        NSApp.mainMenu=main
        window=NSWindow(contentRect:NSRect(x:0,y:0,width:1190,height:760),styleMask:[.titled,.closable,.miniaturizable,.resizable],backing:.buffered,defer:false)
        window.title="Skill Manager"
        window.isReleasedWhenClosed=false
        window.contentView=NSHostingView(rootView:Shell(m:model))
        window.contentMinSize=NSSize(width:960,height:600)
        window.center()
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps:true)
        #if SNAPSHOT
        Task {await capture(model)}
        #endif
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool {true}
}
@main struct Manager {
    @MainActor static func main(){
        let app=NSApplication.shared
        let delegate=AppDelegate()
        app.setActivationPolicy(.regular)
        app.delegate=delegate
        withExtendedLifetime(delegate){app.run()}
    }
}

struct InstallationReview:View {
    @ObservedObject var m:Store
    let review:Review
    @State private var approved=false
    var body:some View {
            VStack(alignment:.leading,spacing:16){
                Text("Review installation").font(.title.bold())
                Text((review.dest as NSString).abbreviatingWithTildeInPath).textSelection(.enabled)
                if review.agent=="Codex" {Text("Other assistants can also read this shared folder.").fontWeight(.medium)}
                Text("Includes supporting files. Skill Manager never runs them. Agents may use them after installation.").foregroundStyle(Theme.muted)
                List(review.changes.keys.sorted(),id:\.self){name in
                    VStack(alignment:.leading){
                        Text((review.changes[name]=="" ? "Add  ":"Back up and replace  ")+name).fontWeight(.semibold)
                        let item=m.chosen.first{$0.name==name}
                        Text(item?.origin=="Built-in" ? "Built-in Library" : ((item?.path ?? "") as NSString).abbreviatingWithTildeInPath).font(.caption).textSelection(.enabled)
                        if let risks=review.risks[name] {
                            RiskList(files:risks,manifest:item?.path)
                        }
                    }.padding(.vertical,4)
                }
                if !review.risks.isEmpty {
                    Toggle("I reviewed the flagged files and approve installing them.",isOn:$approved)
                        .toggleStyle(.checkbox)
                }
                HStack {
                    Button("Cancel"){m.review=nil}.keyboardShortcut(.cancelAction)
                    Spacer()
                    Button(review.changes.count==1 ? "Apply 1 change" : "Apply \(review.changes.count) changes"){m.apply(review,approved:approved)}.buttonStyle(.borderedProminent).disabled(!review.risks.isEmpty && !approved)
                }
            }.padding(24).frame(width:620,height:review.risks.isEmpty ? 470:550).background(Theme.back)
    }
}

struct RiskList:View {
    let files:[String:String]
    let manifest:String?
    var body:some View {
        if !files.isEmpty {
            VStack(alignment:.leading,spacing:8) {
                Label("Files requiring review",systemImage:"exclamationmark.triangle").font(.headline)
                ForEach(files.keys.sorted(),id:\.self) { path in
                    VStack(alignment:.leading,spacing:2) {
                        Text(verbatim:path).font(.system(.subheadline,design:.monospaced)).textSelection(.enabled).fixedSize(horizontal:false,vertical:true)
                        Text(files[path] ?? "").font(.caption).foregroundStyle(Theme.muted)
                    }
                }
                if let manifest {
                    Button("Show package in Finder") {
                        NSWorkspace.shared.activateFileViewerSelecting([URL(fileURLWithPath:manifest)])
                    }.buttonStyle(.borderless)
                } else {
                    Text("Import saves inactive data only. Review before installing.").font(.caption)
                }
            }.padding(12).frame(maxWidth:.infinity,alignment:.leading)
            .background(Color.orange.opacity(0.12),in:RoundedRectangle(cornerRadius:10))
        }
    }
}
