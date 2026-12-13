from radon import App
app=App('Radon GUI smoke test',400,300)
label=app.label('Before'); entry=app.input('Radon'); button=app.button('Test',lambda:label.configure(text=entry.get()))
button.invoke(); assert label.cget('text')=='Radon'
values=[]
app.tween(0,100,values.append,duration=.1)
def finish():
    assert values and abs(values[-1]-100)<.001
    print('GUI controls and tween passed'); app.root.destroy()
app.after(300,finish); app.show()
