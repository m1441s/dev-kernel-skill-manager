import AppKit
let image=NSImage(size:NSSize(width:1024,height:1024))
image.lockFocus()
let tile=NSBezierPath(roundedRect:NSRect(x:72,y:72,width:880,height:880),xRadius:204,yRadius:204)
NSGradient(starting:NSColor(srgbRed:0.14,green:0.24,blue:0.39,alpha:1),ending:NSColor(srgbRed:0.025,green:0.048,blue:0.105,alpha:1))!.draw(in:tile,angle:-66)
NSColor(white:1,alpha:0.16).setStroke();tile.lineWidth=6;tile.stroke()
func line(_ coords:[(Int,Int)],_ color:NSColor,_ width:CGFloat){
 let p=NSBezierPath()
 for (i,c) in coords.enumerated(){let a=NSPoint(x:c.0,y:c.1);if i==0{p.move(to:a)}else{p.line(to:a)}}
 color.setStroke();p.lineWidth=width;p.lineJoinStyle = .round;p.lineCapStyle = .round;p.stroke()
}
let mint=NSColor(srgbRed:0.22,green:0.93,blue:0.86,alpha:1)
line([(261,355),(261,669),(342,669),(426,590),(426,434),(342,355),(261,355)],.white,67)
line([(549,355),(549,669)],mint,67)
line([(765,669),(587,512),(765,355)],mint,67)
line([(417,792),(607,792)],mint,22)
line([(417,232),(607,232)],mint,22)
image.unlockFocus()
try NSBitmapImageRep(data:image.tiffRepresentation!)!.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"mark.png"))
