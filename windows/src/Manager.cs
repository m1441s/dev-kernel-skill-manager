using System;
using System.IO;
using System.Text;
using System.Linq;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading.Tasks;
using System.Drawing;
using System.Windows.Forms;
using System.Web.Script.Serialization;
using System.Reflection;
using D=System.Collections.Generic.Dictionary<string,object>;
[assembly:AssemblyTitle("DEV KERNEL Skill Manager")]
[assembly:AssemblyVersion("0.2.1.0")]

static class Engine {
    public static readonly string Root=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"engine");
    public static JavaScriptSerializer Codec(){return new JavaScriptSerializer{MaxJsonLength=67108864};}
    public static D Parse(string text){
        var result=Codec().Deserialize<D>(text);
        if(result.ContainsKey("error"))throw new Exception(result["error"].ToString());
        return result;
    }
    public static D Call(D args){
        var psi=new ProcessStartInfo(Path.Combine(Root,"python.exe"),"-I -B -X utf8 bridge.py"){
            WorkingDirectory=Root,UseShellExecute=false,CreateNoWindow=true,
            RedirectStandardOutput=true,RedirectStandardInput=true,RedirectStandardError=true,
            StandardOutputEncoding=Encoding.UTF8, StandardErrorEncoding=Encoding.UTF8};
        using(var p=Process.Start(psi)){
            var output=p.StandardOutput.ReadToEndAsync();
            var errors=p.StandardError.ReadToEndAsync();
            var bytes=Encoding.UTF8.GetBytes(Codec().Serialize(args));
            p.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
            p.StandardInput.BaseStream.Close();
            p.WaitForExit();
            if(p.ExitCode!=0)throw new Exception("The local engine stopped. "+errors.Result);
            return Parse(output.Result);
        }
    }
    public static string S(D d,string k){return d.ContainsKey(k)?Convert.ToString(d[k]):"";}
    public static IEnumerable<T> Rows<T>(object x){return ((System.Collections.IEnumerable)x).Cast<T>();}
    public static string Risks(D d){
        return string.Join("\r\n",d.Select(x=>"   "+x.Key+"  —  "+x.Value));
    }
}
class Manager:Form {
    static Color Teal=Color.FromArgb(0,99,97),Ink=Color.FromArgb(30,46,55),Paper=Color.FromArgb(243,246,248);
    Label title=new Label(),status=new Label(),counts=new Label();
    TreeView tree=new TreeView();
    ComboBox origin=Combo(),provider=Combo(),dest=Combo(),preset=Combo(),category=Combo();
    TextBox search=new TextBox(),detail=Reader(),query=new TextBox(),remote=Reader();
    ComboBox license=Combo(),stars=Combo(),date=Combo(),gitCategory=Combo();
    ListBox result=new ListBox();
    Button openRepo,importButton;
    Panel library=new Panel(),github=new Panel(),body=new Panel();
    FlowLayoutPanel actions=Bar(),top=Bar(),extra=Bar();
    List<string> custom=new List<string>();
    List<D> skills=new List<D>(),repos=new List<D>(),paths=new List<D>(),display=new List<D>();
    D presets=new D(),preview;
    string[] categories={},targets={};
    string mode="All skills",repo="";
    HashSet<string> selected=new HashSet<string>(),expanded=new HashSet<string>();
    bool building,busy,checkedOnly;
    static string S(D d,string k){return Engine.S(d,k);}
    static IEnumerable<T> Rows<T>(object x){return Engine.Rows<T>(x);}
    static ComboBox Combo(){return new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Width=148,FlatStyle=FlatStyle.Standard};}
    static FlowLayoutPanel Bar(){return new FlowLayoutPanel{Dock=DockStyle.Top,AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,Padding=new Padding(4),WrapContents=true};}
    static TextBox Reader(){return new TextBox{Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Vertical,Dock=DockStyle.Fill,BackColor=Color.White,ForeColor=Ink,BorderStyle=BorderStyle.None,MaxLength=0};}
    static Panel Surface(Control child){
        Panel p=new Panel{Dock=DockStyle.Fill,Padding=new Padding(16),BackColor=Color.White};p.Controls.Add(child);return p;
    }
    static Button B(string name,Action run,bool strong=false){
        Button b=new Button{Text=name,AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,FlatStyle=FlatStyle.Flat,ForeColor=strong?Color.White:Ink,BackColor=strong?Teal:Color.White,Padding=new Padding(8,3,8,3),UseVisualStyleBackColor=false};
        b.FlatAppearance.BorderSize=0;b.Click+=(a,e)=>run();return b;
    }
    static void Options(ComboBox box,IEnumerable<string> choices,string first,string label){
        var old=box.SelectedItem as string;box.AccessibleName=label;
        box.Items.Clear();if(first!=null)box.Items.Add(first);
        foreach(string s in choices)box.Items.Add(s);
        if(box.Items.Count>0)box.SelectedIndex=old!=null && box.Items.Contains(old)?box.Items.IndexOf(old):0;
    }
    static string Lines(string t){return t.Replace("\r\n","\n").Replace("\n","\r\n");}
    static SplitContainer Split(Control left,Control right){
        var split=new SplitContainer{Dock=DockStyle.Fill,Width=900,SplitterWidth=8,SplitterDistance=460,Panel1MinSize=250,Panel2MinSize=245};
        split.Panel1.Controls.Add(Surface(left));split.Panel2.Controls.Add(Surface(right));return split;
    }
    Manager(){
        Text="DEV KERNEL Skill Manager 0.2.1";Font=new Font("Segoe UI",10);AutoScaleMode=AutoScaleMode.Dpi;
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);StartPosition=FormStartPosition.CenterScreen;
        Size=new Size(1190,800);MinimumSize=new Size(940,650);BackColor=Paper;ForeColor=Ink;KeyPreview=true;
        var rail=new FlowLayoutPanel{Dock=DockStyle.Left,FlowDirection=FlowDirection.TopDown,WrapContents=false,AutoScroll=true,Width=204,Padding=new Padding(10,16,8,8),BackColor=Color.FromArgb(224,234,237)};
        rail.Controls.Add(new Label{Text="DEV KERNEL\r\nSkill Manager",Font=new Font(Font,FontStyle.Bold),Height=68,Width=171,Padding=new Padding(8,3,0,0)});
        foreach(var n in new[]{"All skills","Built-in library","Discovered skills","Installed skills","Imported","Discover online","Presets","Scan folders","Add folder…","Roll back…"}){
            string name=n;
            var b=B(n,()=>Navigate(name));b.Width=172;b.Height=37;b.AutoSize=false;b.TextAlign=ContentAlignment.MiddleLeft;b.BackColor=rail.BackColor;
            rail.Controls.Add(b);
        }
        body.Dock=DockStyle.Fill;body.Padding=new Padding(12);
        title.Dock=DockStyle.Top;title.Height=48;title.Font=new Font("Segoe UI",18,FontStyle.Bold);title.Text=mode;
        status.Dock=DockStyle.Bottom;status.Height=38;status.TextAlign=ContentAlignment.MiddleLeft;status.AutoEllipsis=true;
        library.Dock=github.Dock=DockStyle.Fill;github.Visible=false;
        tree.Dock=DockStyle.Fill;tree.CheckBoxes=true;tree.ShowLines=false;tree.HideSelection=false;tree.ItemHeight=31;tree.BorderStyle=BorderStyle.None;
        tree.AfterCheck+=OnCheck;tree.AfterSelect+=(a,e)=>ShowSkill(e.Node);
        tree.AfterExpand+=(a,e)=>{if(!building)expanded.Add(e.Node.Name);};
        tree.AfterCollapse+=(a,e)=>{if(!building)expanded.Remove(e.Node.Name);};
        search.Width=205;search.AccessibleName="Search skills";search.TextChanged+=(a,e)=>RefreshList();
        origin.SelectedIndexChanged+=(a,e)=>RefreshList();provider.SelectedIndexChanged+=(a,e)=>RefreshList();
        top.Controls.AddRange(new Control[]{new Label{Text="Search",AutoSize=true,Padding=new Padding(0,5,0,0)},search,origin,provider,B("Expand",()=>tree.ExpandAll()),B("Collapse",()=>tree.CollapseAll())});
        preset.Width=210;category.Width=205;
        extra.Controls.AddRange(new Control[]{preset,B("Select preset",LoadPreset),B("Save",()=>SavePreset(false)),B("Reset",()=>SavePreset(true)),category,B("Set category",SetCategory)});
        actions.Dock=DockStyle.Bottom;counts.AutoSize=true;counts.Padding=new Padding(0,8,4,0);
        actions.Controls.AddRange(new Control[]{counts,B("Selected only",()=>{checkedOnly=!checkedOnly;RefreshList();}),B("Clear",()=>{selected.Clear();checkedOnly=false;RefreshList();}),dest,B("Review…",Review,true),B("Export…",Export)});
        library.Controls.Add(Split(tree,detail));library.Controls.Add(extra);library.Controls.Add(top);library.Controls.Add(actions);
        OnlineLayout();body.Controls.Add(library);body.Controls.Add(github);body.Controls.Add(title);body.Controls.Add(status);
        Controls.Add(body);Controls.Add(rail);
        Shown+=(a,e)=>Scan();
        KeyDown+=(a,e)=>{if(e.Control && e.KeyCode==Keys.F){(github.Visible?query:search).Focus();e.SuppressKeyPress=true;}if(e.Control&&e.KeyCode==Keys.R&&!busy){Scan();e.SuppressKeyPress=true;}};
        FormClosing+=(a,e)=>{if(busy && e.CloseReason==CloseReason.UserClosing){e.Cancel=true;status.Text="Wait for the current operation to finish."; }};
    }
    async void Run(string op,D req,Action<D> done){
        if(busy)return;
        busy=true;req["op"]=op;req["custom"]=custom.ToArray();status.Text="Working…  "+op;
        foreach(Control c in Controls)c.Enabled=false;
        D response=null;
        try{response=await Task.Run(()=>Engine.Call(req));}
        catch(Exception e){status.Text=e.Message;MessageBox.Show(this,e.Message,"Skill Manager",MessageBoxButtons.OK,MessageBoxIcon.Warning);}
        finally{busy=false;foreach(Control c in Controls)c.Enabled=true;}
        if(response!=null){status.Text=S(response,"message");done(response);}
    }
    void Scan(){Run("scan",new D(),Sync);}
    void Sync(D r){
        building=true;
        skills=Rows<D>(r["skills"]).ToList();presets=(D)r["presets"];targets=Rows<string>(r["targets"]).ToArray();categories=Rows<string>(r["categories"]).ToArray();
        selected.IntersectWith(skills.Where(Eligible).Select(s=>S(s,"id")));
        Options(origin,new[]{"Built-in","Discovered","Imported"},"All sources","Source");
        Options(provider,skills.Select(s=>S(s,"agent")).Distinct().OrderBy(v=>v),"All agents","Agent");
        Options(category,categories,null,"Category");Options(preset,presets.Keys.OrderBy(n=>n),null,"Preset");
        Options(dest,new[]{"Codex","Claude Code","OpenCode","Antigravity","Chatbox","Hermes","Manual export"},null,"Destination");
        Options(gitCategory,categories,"All categories","Package category");
        building=false;RefreshList();status.Text=skills.Count+" skills    •    Detected: "+string.Join(", ",Rows<string>(r["agents"]));
    }
    void Navigate(string n){
        if(n=="Scan folders"){Scan();return;}
        if(n=="Add folder…"){string p=Folder("Add a trusted skill directory");if(p!=null){if(!custom.Contains(p))custom.Add(p);Navigate("Imported");Scan();}return;}
        if(n=="Roll back…"){Run("undo",new D(),r=>{if(Confirm(S(r,"message")))Run("restore",new D{{"token",r["token"]}},z=>Scan());});return;}
        github.Visible=n=="Discover online";library.Visible=!github.Visible;title.Text=n;
        if(github.Visible){query.Focus();return;}
        building=true;mode=n;checkedOnly=false;search.Clear();if(origin.Items.Count>0)origin.SelectedIndex=provider.SelectedIndex=0;building=false;RefreshList();
        if(n=="Presets"){preset.Focus();status.Text="Choose a preset and click Select preset. Save replaces its selection with the checked skills.";}
    }
    bool Eligible(D s){return S(s,"issue")=="" && S(s,"digest")!="";}
    bool Match(D s){
        var src=S(s,"origin");
        if(mode=="Built-in library"&&src!="Built-in"||mode=="Discovered skills"&&src!="Discovered"||mode=="Imported"&&src!="Imported"||mode=="Installed skills"&&!S(s,"installed").StartsWith("Managed"))return false;
        if(origin.SelectedIndex>0&&origin.Text!=src||provider.SelectedIndex>0&&provider.Text!=S(s,"agent")||checkedOnly&&!selected.Contains(S(s,"id")))return false;
        return string.Join(" ",new[]{"name","desc","agent","category","state","author"}.Select(k=>S(s,k))).IndexOf(search.Text.Trim(),StringComparison.OrdinalIgnoreCase)>=0;
    }
    void RefreshList(){
        if(building)return;building=true;tree.BeginUpdate();
        var old=tree.SelectedNode==null?"":tree.SelectedNode.Name;tree.Nodes.Clear();TreeNode focus=null,first=null;
        foreach(string cat in categories){
            var group=new TreeNode{ Name=cat,ForeColor=Teal };
            foreach(var s in skills.Where(i=>S(i,"category")==cat&&Match(i))){
                var id=S(s,"id");var node=new TreeNode(S(s,"name")+"   ·   "+S(s,"agent")+(S(s,"state")=="Unique"?"":"   ·   "+S(s,"state"))){Name=id,Tag=s,Checked=selected.Contains(id),ForeColor=Eligible(s)?Ink:Color.Gray};
                group.Nodes.Add(node);if(first==null)first=node;if(old==id)focus=node;
            }
            if(group.Nodes.Count>0){tree.Nodes.Add(group);if(search.Text!=""||checkedOnly||expanded.Contains(cat))group.Expand();}
        }
        Count();tree.EndUpdate();building=false;detail.Clear();
        if(focus!=null && focus.Parent.IsExpanded)tree.SelectedNode=focus;
        else if(first!=null && first.Parent.IsExpanded)tree.SelectedNode=first;
        else detail.Text=first==null?"No matching skills.":"Expand a category to inspect skills. Check a group to select eligible matches.";
    }
    void Count(){
        int visible=0;
        foreach(TreeNode group in tree.Nodes){
            int n=0,eligible=0;
            foreach(TreeNode node in group.Nodes){if(Eligible((D)node.Tag))eligible++;if(node.Checked)n++;}
            visible+=n;group.Checked=n==eligible&&n>0;
            group.Text=group.Name+"   "+n+"/"+group.Nodes.Count+(n>0&&n<eligible?"   (partial)":"");
        }
        counts.Text=selected.Count+" selected"+(visible<selected.Count?" · "+(selected.Count-visible)+" hidden":"");
    }
    void OnCheck(object sender,TreeViewEventArgs e){
        if(building||e.Action==TreeViewAction.Unknown)return;building=true;
        var n=e.Node;
        foreach(var child in n.Tag==null?n.Nodes.Cast<TreeNode>():new[]{n}.AsEnumerable()){
            var s=(D)child.Tag;child.Checked=n.Checked&&Eligible(s);
            if(child.Checked)selected.Add(child.Name);else selected.Remove(child.Name);
        }
        Count();building=false;
        if(checkedOnly)BeginInvoke(new Action(RefreshList));
    }
    void ShowSkill(TreeNode n){
        if(n==null||building)return;
        var s=n.Tag as D;if(s==null){detail.Text=n.Text+"\r\nCheck the group to select matching skills.";return;}
        category.SelectedItem=S(s,"category");
        var t=new StringBuilder();t.AppendLine(S(s,"name")).AppendLine().AppendLine(S(s,"desc")).AppendLine();
        if(!Eligible(s))t.AppendLine("Preview only: "+S(s,"issue"));
        var risk=(D)s["risks"];if(risk.Count>0)t.AppendLine("FILES REQUIRING REVIEW").AppendLine(Engine.Risks(risk)).AppendLine();
        foreach(string k in new[]{"category","author","license","agent","installed","compat","dependencies","version","url","commit","state","path","digest"})
            if(S(s,k)!="")t.AppendLine(k.ToUpperInvariant()+"   "+S(s,k)).AppendLine();
        detail.Text=Lines(t.AppendLine("SKILL.md").AppendLine(S(s,"markdown")).ToString());
    }
    void LoadPreset(){
        if(!presets.ContainsKey(preset.Text))return;
        Navigate("All skills");selected=new HashSet<string>(Rows<string>(presets[preset.Text]));
        selected.IntersectWith(skills.Where(Eligible).Select(s=>S(s,"id")));checkedOnly=true;RefreshList();
    }
    bool Confirm(string text){return MessageBox.Show(this,text,"Skill Manager",MessageBoxButtons.YesNo,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)==DialogResult.Yes;}
    void SavePreset(bool reset){
        if(!presets.ContainsKey(preset.Text)||!Confirm((reset?"Reset ":"Save current selection to ")+preset.Text+"?"))return;
        Run("preset",new D{{"name",preset.Text},{"reset",reset},{"ids",selected.ToArray()}},Sync);
    }
    void SetCategory(){
        var n=tree.SelectedNode;if(n==null||n.Tag==null)return;
        Run("category",new D{{"id",n.Name},{"category",category.Text}},Sync);
    }
    string Folder(string text){using(var d=new FolderBrowserDialog{Description=text})return d.ShowDialog(this)==DialogResult.OK?d.SelectedPath:null;}
    D Chosen(){return skills.Where(s=>selected.Contains(S(s,"id"))).ToDictionary(s=>S(s,"id"),s=>s["digest"]);}
    void Export(){
        if(selected.Count==0){status.Text="Check skills first.";return;}
        var p=Folder("Choose an export parent outside agent folders");
        if(p!=null)Run("export",new D{{"parent",p},{"chosen",Chosen()}},r=>MessageBox.Show(this,S(r,"message")));
    }
    void Review(){
        if(selected.Count==0){status.Text="Check skills first.";return;}
        if(!targets.Contains(dest.Text)){if(Confirm("No verified direct destination. Export the selected packages instead?"))Export();return;}
        var ids=Chosen();var agent=dest.Text;
        Run("review",new D{{"agent",agent},{"chosen",ids}},r=>{
            var changes=(D)r["changes"];var risks=(D)r["risks"];
            var t=new StringBuilder().AppendLine(S(r,"destination")).AppendLine(agent=="Codex"?"Other assistants may read this shared directory.":"").AppendLine();
            foreach(var item in changes){
                t.AppendLine((item.Value.ToString()==""?"ADD  ":"BACK UP AND REPLACE  ")+item.Key);
                t.AppendLine(S(skills.First(s=>ids.ContainsKey(S(s,"id"))&&S(s,"name")==item.Key),"path"));
                if(risks.ContainsKey(item.Key))t.AppendLine("FILES REQUIRING REVIEW").AppendLine(Engine.Risks((D)risks[item.Key]));
                t.AppendLine();
            }
            using(var form=new Form{Text="Review installation",Size=new Size(700,535),MinimumSize=new Size(570,400),StartPosition=FormStartPosition.CenterParent,Font=Font}){
                var text=Reader();text.Text=t.ToString();
                var bar=Bar();bar.Dock=DockStyle.Bottom;
                var accept=new CheckBox{Text="I reviewed and approve the flagged files",AutoSize=true,Visible=risks.Count>0};
                var apply=B("Apply",()=>form.DialogResult=DialogResult.OK,true);apply.Enabled=risks.Count==0;
                accept.CheckedChanged+=(a,e)=>apply.Enabled=accept.Checked;
                var cancel=B("Cancel",()=>form.DialogResult=DialogResult.Cancel);
                bar.Controls.AddRange(new Control[]{accept,cancel,apply});form.CancelButton=cancel;
                form.Controls.Add(Surface(text));form.Controls.Add(bar);
                if(form.ShowDialog(this)!=DialogResult.OK||risks.Count>0&&!accept.Checked)return;
            }
            Run("apply",new D{{"agent",agent},{"chosen",ids},{"changes",changes},{"approvedRisks",risks}},z=>{selected.Clear();checkedOnly=false;MessageBox.Show(this,S(z,"message"));Scan();});
        });
    }
    void OnlineLayout(){
        var header=Bar();var filters=Bar();
        query.Width=390;query.AccessibleName="GitHub query or repository URL";
        query.KeyDown+=(a,e)=>{if(e.KeyCode==Keys.Enter){e.SuppressKeyPress=true;SearchOnline();}};
        openRepo=B("Open / preview",OpenOnline);importButton=B("Import…",Import,true);importButton.Enabled=false;
        header.Controls.AddRange(new Control[]{query,B("Search GitHub",SearchOnline,true),B("Results",()=>{repo="";paths.Clear();DisplayResults();}),openRepo,importButton});
        Options(license,new[]{"MIT","BSD-2-Clause","BSD-3-Clause","CC0-1.0","Apache-2.0"},"Any license","License");
        Options(stars,new[]{"10+ stars","100+ stars","1000+ stars"},"Any popularity","Minimum stars");
        Options(date,new[]{"7 days","30 days","90 days","365 days"},"Last updated","Updated within");
        gitCategory.Width=190;
        foreach(var c in new[]{license,stars,date,gitCategory}){filters.Controls.Add(c);c.SelectedIndexChanged+=(a,e)=>DisplayResults();}
        result.Dock=DockStyle.Fill;result.BorderStyle=BorderStyle.None;result.HorizontalScrollbar=true;result.IntegralHeight=false;
        result.DoubleClick+=(a,e)=>OpenOnline();result.SelectedIndexChanged+=(a,e)=>{
            preview=null;importButton.Enabled=false;
            if(result.SelectedIndex<0||result.SelectedIndex>=display.Count)return;
            var item=display[result.SelectedIndex];remote.Text=repo==""?S(item,"repo")+"\r\n"+S(item,"license")+"   ·   "+S(item,"stars")+" stars   ·   "+S(item,"updated")+"\r\n\r\n"+Lines(S(item,"desc")):S(item,"path")+"\r\nOpen to verify the license and preview this package.";
        };
        github.Controls.Add(Split(result,remote));github.Controls.Add(filters);github.Controls.Add(header);
        remote.Text="Enter a search term or a public URL such as https://github.com/obra/superpowers. Open a repository to check its skill files.";
    }
    void DisplayResults(){
        result.Items.Clear();display.Clear();preview=null;importButton.Enabled=false;remote.Clear();
        bool list=repo=="";
        license.Enabled=stars.Enabled=date.Enabled=list;gitCategory.Enabled=!list;
        foreach(var item in list?repos:paths){
            if(list){
                if(license.SelectedIndex>0&&license.Text!=S(item,"license"))continue;
                if(stars.SelectedIndex>0&&Convert.ToInt32(item["stars"])<int.Parse(stars.Text.Split('+')[0]))continue;
                if(date.SelectedIndex>0&&string.CompareOrdinal(S(item,"updated"),DateTime.UtcNow.AddDays(-int.Parse(date.Text.Split(' ')[0])).ToString("yyyy-MM-dd",System.Globalization.CultureInfo.InvariantCulture))<0)continue;
            }else if(gitCategory.SelectedIndex>0&&gitCategory.Text!=S(item,"category"))continue;
            display.Add(item);
            result.Items.Add(list?S(item,"repo")+"   ·   "+S(item,"license")+"   ·   "+S(item,"stars")+" stars":S(item,"path"));
        }
        if(display.Count>0)result.SelectedIndex=0;
        else remote.Text="No matches. Try another query or clear filters.";
    }
    void SearchOnline(){Run("search",new D{{"q",query.Text}},r=>{repo="";repos=Rows<D>(r["repos"]).ToList();DisplayResults();});}
    void OpenOnline(){
        if(result.SelectedIndex<0||busy)return;
        D row=display[result.SelectedIndex];
        if(repo==""){
            Run("discover",new D{{"repo",S(row,"repo")}},r=>{repo=S(row,"repo");paths=Rows<D>(r["paths"]).ToList();gitCategory.SelectedIndex=0;DisplayResults();});return;
        }
        Run("preview",new D{{"repo",repo},{"path",row["path"]},{"commit",row["commit"]}},r=>{
            preview=(D)r["preview"];
            var t=new StringBuilder();
            foreach(string k in new[]{"name","desc","repo","path","category","author","license","commit"})t.AppendLine(S(preview,k)).AppendLine();
            var risk=(D)preview["risks"];
            if(risk.Count>0)t.AppendLine("FILES REQUIRING REVIEW").AppendLine(Engine.Risks(risk));
            t.AppendLine("PACKAGE FILES").AppendLine(string.Join("\r\n",Rows<string>(preview["files"]))).AppendLine().AppendLine(S(preview,"markdown"));
            remote.Text=Lines(t.ToString());importButton.Enabled=true;
        });
    }
    void Import(){
        if(preview==null||!Confirm("Save "+S(preview,"name")+" as an inactive copy? No scripts will run."))return;
        Run("import",new D{{"repo",repo},{"path",preview["path"]},{"commit",preview["commit"]}},r=>{
            MessageBox.Show(this,S(r,"message"));Navigate("Imported");Scan();
        });
    }
    [STAThread] public static int Main(string[] args){
        if(args.Length==1 && args[0]=="--check-library"){
            try{
                D db=Engine.Call(new D{{"op","scan"}});
                return Rows<D>(db["skills"]).Count(s=>S(s,"origin")=="Built-in")==100&&((D)db["presets"]).Count==9?0:2;
            }catch{return 1;}
        }
        Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new Manager());return 0;
    }
}
