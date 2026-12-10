class Animal:

    def __init__(self,name,age):
        self.name = name
        self.age = age

    def speak(self):
        if Dog.speak:
            return f'Bark!'
        elif Cat.speak:
            return f'Meow'
        else:
            return f'Animal Noise'

    def __str__(self):
        return f'I am an animal!'

class Cat(Animal):
    scratches = 0

    def __init__(self, name, age):
        super().__init__(name, age)
        
    def speak(self):
        return super().speak()
    
    def scratch(self):
        self.scratches+=1
        return f'You have been scratched silly dog!'

class Dog(Cat):

    def __init__(self, name, age):
        super().__init__(name, age)

    def speak(self):
        return super().speak()
        
    def bite(self):
        if self.scratches == 0:
            return f'{dog.name}: Bite... {cat.name}: {self.scratch()}'


dog = Dog('Buster',14)
cat = Cat('Nibbles',12)

print(dog.bite())


    



